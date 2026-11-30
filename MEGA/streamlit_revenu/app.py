"""
Parité à l'heure, écart à la retraite – tableau de bord « Revenu »
Prototype Streamlit reproduisant le tableau de bord construit dans Claude.

Lancer :  streamlit run app.py
Données : dossier data/ (copies des tableaux du domaine « Revenu »
de l'Observatoire de l'égalité entre les genres, mega.public.lu).
"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Parité à l'heure, écart à la retraite",
    page_icon="📊",
    layout="wide",
)

DATA = Path(__file__).parent / "data"

# Couleurs du logo de l'Observatoire
VIOLET = "#5400EA"     # femmes
TURQUOISE = "#00A3A1"  # hommes (référence 100 €)
MAGENTA = "#FF0164"    # écarts / propriété publique
CORAIL = "#FF6E4F"     # propriété privée
GRIS = "#B8B8B8"       # moyenne / référence neutre
TEXTE = "#111111"
MUET = "#5C5C5C"

NBSP = " "
NNBSP = " "

st.markdown(
    """
    <style>
    .block-container { max-width: 1200px; padding-top: 2rem; }
    h1 { font-weight: 400; }
    .lede { font-size: 1.25rem; line-height: 1.45; max-width: 60rem; }
    .sub { color: #5C5C5C; max-width: 60rem; }
    .bridge { border-left: 3px solid #E0E0E0; padding-left: 1rem; margin: 1.5rem 0;
              max-width: 60rem; line-height: 1.5; }
    .card { background: #FFFFFF; border: 1px solid #E0E0E0; border-radius: 8px;
            padding: 1rem 1.2rem; height: 100%; }
    .card-label { font-weight: 600; }
    .big { font-family: Georgia, serif; font-size: 2.2rem; margin: 0.2rem 0; }
    .note { font-size: 0.85rem; margin: 0.3rem 0; }
    .cap { font-size: 0.8rem; color: #5C5C5C; margin: 0.4rem 0 0; }
    .cmp-head { display: flex; justify-content: space-between; align-items: baseline;
                gap: 0.5rem; margin-top: 0.6rem; }
    .cmp-label { font-weight: 600; }
    .cmp-val { font-family: Georgia, serif; font-size: 1.25rem; white-space: nowrap; }
    .detail { font-size: 0.8rem; color: #5C5C5C; margin: 0; }
    .legend { font-size: 0.8rem; color: #5C5C5C; display: flex; flex-wrap: wrap;
              gap: 1rem; margin: 0.2rem 0 0.4rem; }
    .sw { display: inline-block; width: 10px; height: 10px; border-radius: 2px;
          margin-right: 6px; vertical-align: middle; }
    .swl { display: inline-block; width: 0; height: 12px; margin-right: 6px;
           border-left: 2px dashed; vertical-align: middle; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Mise en forme des nombres (français)
# ---------------------------------------------------------------------------


def fr(v: float, dec: int = 1) -> str:
    s = f"{v:,.{dec}f}".replace(",", NNBSP).replace(".", ",")
    return s.replace("-", "−")


def pct(v: float) -> str:
    return f"{fr(v, 1)}{NBSP}%"


def eur(v: float, dec: int = 2) -> str:
    return f"{fr(v, dec)}{NBSP}€"


def legend(items) -> str:
    """items = [(type, couleur, libellé)] avec type 'sw' (carré) ou 'line' (pointillé)."""
    parts = []
    for kind, color, label in items:
        if kind == "line":
            parts.append(f'<span><i class="swl" style="border-color:{color}"></i>{label}</span>')
        else:
            parts.append(f'<span><i class="sw" style="background:{color}"></i>{label}</span>')
    return f'<div class="legend">{"".join(parts)}</div>'


# ---------------------------------------------------------------------------
# Données
# ---------------------------------------------------------------------------


@st.cache_data
def load():
    d = {name: pd.read_csv(DATA / f"{name}.csv") for name in [
        "ecart_horaire", "ecart_global", "pension", "propriete",
        "secteurs", "age", "salaires_annuels", "personnes_seules",
    ]}
    # « Pour 100 € perçus par un homme » = 100 − écart
    for name in ["propriete", "secteurs", "age"]:
        d[name]["pour100"] = (100 - d[name]["ecart"]).round(2)
    sa = d["salaires_annuels"]
    sa["ecart"] = ((sa["hommes"] - sa["femmes"]) / sa["hommes"] * 100).round(1)
    sa["pour100"] = (sa["femmes"] / sa["hommes"] * 100).round(2)
    ps = d["personnes_seules"]
    ps["femmes100"] = (ps["femmes"] * 100).round(0)
    ps["hommes100"] = (ps["hommes"] * 100).round(0)
    return d


D = load()


def last(df: pd.DataFrame) -> pd.Series:
    return df.sort_values("annee").iloc[-1]


h_last, g_last, p_last = last(D["ecart_horaire"]), last(D["ecart_global"]), last(D["pension"])
vitrine = {
    "horaire": round(100 - h_last["ecart"], 2),
    "annuel": round(100 - g_last["ecart"], 2),
    "pension": round(100 - p_last["moyen"], 2),
}

# ---------------------------------------------------------------------------
# Graphiques
# ---------------------------------------------------------------------------

PLOTLY_CONFIG = {"displayModeBar": False}
BASE_LAYOUT = dict(
    separators=", ",
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color=MUET, size=12),
    showlegend=False,
)


def sparkline(df: pd.DataFrame, field: str, y_range) -> go.Figure:
    df = df.sort_values("annee")
    notes = df["statut"].fillna("") if "statut" in df else pd.Series([""] * len(df))
    notes = notes.replace("rupture", "rupture de série")
    fig = go.Figure()
    fig.add_hline(y=0, line=dict(color=GRIS, dash="dot", width=1))
    fig.add_trace(go.Scatter(
        x=df["annee"], y=df[field], mode="lines+markers",
        line=dict(color=MAGENTA, width=2), marker=dict(size=5, color=MAGENTA),
        customdata=notes,
        hovertemplate="%{x} : %{y:.1f} %<br>%{customdata}<extra></extra>",
    ))
    first, lst = df.iloc[0], df.iloc[-1]
    for row, pos in [(first, "top right"), (lst, "top left")]:
        fig.add_annotation(x=row["annee"], y=row[field], text=pct(row[field]),
                           showarrow=False, yshift=12,
                           xanchor="left" if pos == "top right" else "right",
                           font=dict(color=TEXTE, size=12))
    fig.update_layout(**BASE_LAYOUT, height=120, margin=dict(l=4, r=4, t=8, b=20))
    fig.update_xaxes(tickvals=[first["annee"], lst["annee"]], showgrid=False, zeroline=False)
    fig.update_yaxes(range=y_range, visible=False)
    return fig


def line_chart(series, ref, ref_color, fmt, y_suffix) -> go.Figure:
    fig = go.Figure()
    fig.add_hline(y=ref, line=dict(color=ref_color, dash="dash", width=2))
    for name, color, x, y, notes in series:
        fig.add_trace(go.Scatter(
            x=x, y=y, name=name, mode="lines+markers",
            line=dict(color=color, width=2), marker=dict(size=7, color=color),
            customdata=notes,
            hovertemplate=f"{name} · %{{x}} : %{{y}}{y_suffix}<br>%{{customdata}}<extra></extra>",
        ))
        fig.add_annotation(x=list(x)[-1], y=list(y)[-1], text=fmt(list(y)[-1]),
                           showarrow=False, yshift=14, xanchor="right",
                           font=dict(color=TEXTE))
    fig.update_layout(**BASE_LAYOUT, height=280, margin=dict(l=10, r=10, t=10, b=30))
    fig.update_xaxes(showgrid=False, tickformat="d", dtick=None)
    fig.update_yaxes(gridcolor="#EEEEEE", ticksuffix=y_suffix, zeroline=False)
    return fig


def bars100(labels, values, colors) -> go.Figure:
    xmax = max(110, max(values) * 1.06)
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h", marker_color=colors,
        text=[eur(v) for v in values], textposition="outside", cliponaxis=False,
        hovertemplate="%{y} : %{x:.2f} €<extra></extra>",
    ))
    fig.add_vline(x=100, line=dict(color=TURQUOISE, dash="dash", width=2))
    fig.update_layout(**BASE_LAYOUT, height=60 + 42 * len(labels),
                      margin=dict(l=10, r=60, t=10, b=10), bargap=0.35)
    fig.update_xaxes(range=[0, xmax], visible=False)
    fig.update_yaxes(autorange="reversed", ticksuffix="  ")
    return fig


def single_bar(value: float) -> go.Figure:
    fig = go.Figure(go.Bar(x=[value], y=[""], orientation="h", marker_color=VIOLET,
                           hovertemplate="%{x:.2f} €<extra></extra>", width=0.6))
    fig.add_vline(x=100, line=dict(color=TURQUOISE, dash="dash", width=2))
    fig.update_layout(**BASE_LAYOUT, height=34, margin=dict(l=0, r=0, t=4, b=4))
    fig.update_xaxes(range=[0, 110], visible=False)
    fig.update_yaxes(visible=False)
    return fig


# ---------------------------------------------------------------------------
# En-tête
# ---------------------------------------------------------------------------

st.title("Parité à l'heure, écart à la retraite")
st.markdown(
    f'<p class="lede">Pour 100 € perçus par un homme, une femme perçoit '
    f'<b>{eur(vitrine["horaire"])}</b> par heure travaillée, mais seulement '
    f'<b>{eur(vitrine["pension"])}</b> de pension : l\'égalité horaire ne se traduit pas '
    f"en égalité de revenus.</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Vitrine
# ---------------------------------------------------------------------------

st.subheader("Trois indicateurs phares : l'écart grandit de l'heure à la retraite")
st.markdown(
    '<p class="sub">Pour 100 € perçus par les hommes, les femmes perçoivent… Sous chaque '
    "chiffre, l'évolution de l'écart, sur la même échelle pour les trois indicateurs ; "
    "sous la ligne pointillée (0 %), les femmes perçoivent plus.</p>",
    unsafe_allow_html=True,
)

all_gaps = pd.concat([D["ecart_horaire"]["ecart"], D["ecart_global"]["ecart"], D["pension"]["moyen"]])
y_range = [min(0, all_gaps.min()) - 3, all_gaps.max() + 8]

CARDS = [
    dict(
        label="À l'heure travaillée",
        help="Écart non ajusté : différence brute entre le salaire horaire moyen des hommes "
             "et celui des femmes, sans tenir compte du métier, du secteur ou de l'expérience.",
        value=vitrine["horaire"],
        note="Quasi-parité : depuis 2021, les femmes perçoivent un peu plus que les hommes "
             "par heure travaillée.",
        cap="Évolution de l'écart, 2014–2024",
        df=D["ecart_horaire"], field="ecart",
    ),
    dict(
        label="Sur l'année (revenus du travail)",
        help="Écart global de revenus du travail : combine trois éléments, le salaire horaire, "
             "le nombre d'heures payées et la part de femmes et d'hommes qui ont un emploi.",
        value=vitrine["annuel"],
        note="Moins d'heures payées et moins d'emploi : l'écart réapparaît sur l'année. "
             "Dernière donnée disponible : 2018.",
        cap="Évolution de l'écart, 2010–2018",
        df=D["ecart_global"], field="ecart",
    ),
    dict(
        label="À la retraite (pension, 65 ans et plus)",
        help="Écart de pension moyen : différence entre la pension brute moyenne des hommes et "
             "celle des femmes de 65 ans et plus. Il reflète toute la carrière passée.",
        value=vitrine["pension"],
        note="Le plus grand écart du domaine : les femmes perçoivent près d'un tiers de moins.",
        cap="Évolution de l'écart moyen, 2019–2025 (ruptures de série en 2020–2022 et 2025)",
        df=D["pension"], field="moyen",
    ),
]

for col, c in zip(st.columns(3), CARDS):
    with col, st.container(border=True):
        st.metric(c["label"], eur(c["value"]), help=c["help"])
        st.markdown(f'<p class="note">{c["note"]}</p><p class="cap">{c["cap"]}</p>',
                    unsafe_allow_html=True)
        st.plotly_chart(sparkline(c["df"], c["field"], y_range),
                        width="stretch", config=PLOTLY_CONFIG)

st.markdown(
    '<p class="bridge">L\'égalité à l\'heure cache donc un écart qui grandit sur l\'année, '
    "puis à la retraite. Les sections suivantes cherchent où, quand et chez quels groupes il "
    "se forme. Dans toute la suite, la ligne pointillée marque l'égalité : 100 € perçus par "
    "un homme.</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Où ?
# ---------------------------------------------------------------------------

st.subheader("Où ? Une moyenne nationale proche de l'égalité, qui masque des réalités opposées")
st.markdown(
    '<p class="sub">À l\'heure travaillée, les femmes perçoivent plus que les hommes dans '
    "certains secteurs et nettement moins dans d'autres : en moyenne, ces écarts se "
    "compensent.</p>",
    unsafe_allow_html=True,
)

prop = D["propriete"]
prive22 = prop[(prop["type"] == "Propriété privée") & (prop["annee"] == 2022)]["pour100"].iloc[0]
public22 = prop[(prop["type"] == "Propriété publique") & (prop["annee"] == 2022)]["pour100"].iloc[0]
sect = D["secteurs"].sort_values("pour100")
spec = sect.loc[sect["id"] == "specialisees", "pour100"].iloc[0]
ens = sect.loc[sect["id"] == "enseignement", "pour100"].iloc[0]

c1, c2 = st.columns(2)
with c1, st.container(border=True):
    st.markdown(f"**Dans le privé, les femmes perçoivent {eur(prive22)} pour 100 € ; "
                f"dans le public, {eur(public22)} (2022)**")
    st.caption(
        "Salaire horaire des femmes pour 100 € perçus par les hommes, selon que l'entreprise "
        "est sous contrôle public ou privé.",
        help="Propriété publique : entreprises et établissements sous contrôle public. "
             "L'administration publique au sens strict n'est pas comprise dans ces chiffres.",
    )
    st.markdown(legend([("sw", MAGENTA, "Propriété publique"), ("sw", CORAIL, "Propriété privée"),
                        ("line", TURQUOISE, "Hommes = 100 €")]), unsafe_allow_html=True)
    series = []
    for t, color in [("Propriété publique", MAGENTA), ("Propriété privée", CORAIL)]:
        s = prop[prop["type"] == t].sort_values("annee")
        series.append((t, color, s["annee"], s["pour100"], [""] * len(s)))
    fig = line_chart(series, 100, TURQUOISE, eur, " €")
    fig.update_xaxes(tickvals=[2014, 2018, 2022])
    st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG)

with c2, st.container(border=True):
    st.markdown(f"**Dans les activités spécialisées, les femmes perçoivent {eur(spec)} pour "
                f"100 € ; dans l'enseignement, {eur(ens)}**")
    st.caption("Salaire horaire des femmes pour 100 € perçus par les hommes, par secteur "
               "(2024, provisoire).")
    st.markdown(legend([("sw", VIOLET, "Femmes"), ("line", TURQUOISE, "Hommes = 100 €"),
                        ("sw", GRIS, "Moyenne, tous secteurs (référence)")]),
                unsafe_allow_html=True)
    labels = ["Moyenne, tous secteurs" if i == "total" else s
              for i, s in zip(sect["id"], sect["secteur"])]
    colors = [GRIS if i == "total" else VIOLET for i in sect["id"]]
    st.plotly_chart(bars100(labels, list(sect["pour100"]), colors),
                    width="stretch", config=PLOTLY_CONFIG)

st.markdown(
    '<p class="bridge">Au-delà du secteur, l\'écart dépend du moment de la carrière, du nombre '
    "d'heures travaillées et des primes. C'est là que l'égalité à l'heure cesse de se traduire "
    "en égalité sur l'année.</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Quand ?
# ---------------------------------------------------------------------------

st.subheader("Quand ? L'écart apparaît avec l'âge, le temps de travail et les primes")
st.markdown(
    '<p class="sub">Les données par âge comparent des générations différentes en une même '
    "année : elles ne décrivent pas le parcours d'une même personne.</p>",
    unsafe_allow_html=True,
)

c1, c2 = st.columns(2)
with c1, st.container(border=True):
    st.markdown("**Jusqu'à 44 ans, les femmes perçoivent plus par heure travaillée ; "
                "à partir de 45 ans, moins**")
    st.caption("Salaire horaire des femmes pour 100 € perçus par les hommes, par classe "
               "d'âge (2022).")
    st.markdown(legend([("sw", VIOLET, "Femmes"), ("line", TURQUOISE, "Hommes = 100 €")]),
                unsafe_allow_html=True)
    age = D["age"]
    st.plotly_chart(bars100(list(age["classe"]), list(age["pour100"]), [VIOLET] * len(age)),
                    width="stretch", config=PLOTLY_CONFIG)

sa = D["salaires_annuels"].set_index("id")
ROWS = [
    ("etp", "À temps de travail égal",
     "Presque l'égalité : pour une même durée de travail, les salaires annuels sont proches.",
     "Salaire annuel moyen",
     "Équivalent temps plein : salaire recalculé comme si chaque personne travaillait à temps "
     "plein toute l'année, pour comparer à durée de travail égale."),
    ("effectif", "Sur le salaire réellement perçu",
     "L'écart est environ trois fois plus grand : sur l'année, les femmes sont payées pour "
     "moins d'heures de travail.",
     "Salaire annuel moyen", None),
    ("primes", "Sur les primes",
     "Les primes et bonus, plus faibles pour les femmes, ajoutent à l'écart.",
     "Bonus annuels moyens", None),
    ("directeurs", "Aux postes de direction",
     f"Au sommet de la hiérarchie, l'écart est le plus marqué. Il était encore de "
     f"{pct(sa.loc['directeurs_2010', 'ecart'])} en 2010.",
     "Directeurs, cadres de direction et gérants, salaire annuel moyen", None),
]

with c2, st.container(border=True):
    st.markdown("**Sur un an, l'écart grandit avec le temps de travail, les primes et le "
                "niveau de poste (2022)**")
    st.caption("Salaire annuel des femmes pour 100 € perçus par les hommes.")
    st.markdown(legend([("sw", VIOLET, "Femmes"), ("line", TURQUOISE, "Hommes = 100 €")]),
                unsafe_allow_html=True)
    for rid, label, note, detail, help_text in ROWS:
        r = sa.loc[rid]
        info = f' <span title="{help_text}">ⓘ</span>' if help_text else ""
        st.markdown(
            f'<div class="cmp-head"><span class="cmp-label">{label}{info}</span>'
            f'<span class="cmp-val">{eur(r["pour100"])}</span></div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(single_bar(r["pour100"]), width="stretch", config=PLOTLY_CONFIG)
        st.markdown(
            f'<p class="note">{note}</p><p class="detail">{detail} : hommes '
            f'{eur(r["hommes"], 0)}, femmes {eur(r["femmes"], 0)}</p>',
            unsafe_allow_html=True,
        )

st.markdown(
    '<p class="bridge">Les écarts accumulés au fil de la carrière se retrouvent à la retraite. '
    "Ils pèsent surtout sur les personnes qui vivent d'un seul revenu.</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Chez quels groupes ?
# ---------------------------------------------------------------------------

st.subheader("Chez quels groupes ? Les personnes qui vivent d'un seul revenu")
st.markdown(
    '<p class="sub">Le revenu d\'un ménage est supposé partagé à parts égales entre ses '
    "membres : les écarts entre femmes et hommes ne deviennent visibles que dans les ménages "
    "d'un seul adulte.</p>",
    unsafe_allow_html=True,
)

ps = D["personnes_seules"].sort_values("annee")
ps25 = ps[ps["annee"] == 2025].iloc[0]
with st.container(border=True):
    st.markdown(f"**À 65 ans et plus, une femme seule dispose de {eur(ps25['femmes100'], 0)} pour "
                f"100 € d'une personne de moins de 65 ans ; un homme seul, de "
                f"{eur(ps25['hommes100'], 0)} (2025)**")
    st.caption(
        "Revenu médian des personnes de 65 ans et plus vivant seules, pour 100 € de revenu "
        "médian des moins de 65 ans.",
        help="Revenu médian : la moitié des personnes dispose de moins, l'autre moitié de plus. "
             "Il est moins influencé par les très hauts revenus que la moyenne.",
    )
    st.markdown(legend([("sw", VIOLET, "Femmes seules"), ("sw", TURQUOISE, "Hommes seuls"),
                        ("line", GRIS, "Même niveau que les moins de 65 ans")]),
                unsafe_allow_html=True)
    notes = ps["statut"].fillna("").replace("rupture", "rupture de série")
    fig = line_chart(
        [("Femmes seules", VIOLET, ps["annee"], ps["femmes100"], notes),
         ("Hommes seuls", TURQUOISE, ps["annee"], ps["hommes100"], notes)],
        100, GRIS, lambda v: eur(v, 0), " €",
    )
    st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG)
    st.caption("Ruptures de série en 2020, 2021, 2022 et 2025 : comparaisons dans le temps "
               "à lire avec prudence.")

# ---------------------------------------------------------------------------
# Note de lecture et sources
# ---------------------------------------------------------------------------

with st.expander("Note de lecture"):
    st.markdown(
        "- « Pour 100 € perçus par un homme » = montant des femmes / montant des hommes × 100. "
        "Au-dessus de 100 €, les femmes perçoivent plus.\n"
        "- Écart = (montant des hommes − montant des femmes) / montant des hommes. Un écart "
        "négatif signifie que les femmes perçoivent plus.\n"
        "- Salaire horaire et revenus du travail : industrie, construction et services, hors "
        "administration publique.\n"
        "- Les années diffèrent selon les indicateurs : chacun affiche la dernière année "
        "disponible.\n"
        "- Toutes les données proviennent du domaine « Revenu » de l'Observatoire de "
        "l'égalité entre les genres."
    )

with st.expander("Sources"):
    base = "https://mega.public.lu/fr/observatoire-egalite/revenu"
    st.markdown(
        f"- Salaires › Écart de rémunération entre hommes et femmes : « Ecart de rémunération "
        f"entre hommes et femmes », « Ecart global de revenus du travail », « … par type de "
        f"propriété de l'activité économique », « … par activité de la NACE Rév. 2 (non "
        f"ajusté) », « … non ajusté, par âge » — {base}/salaires/ecart-remuneration-hommes-femmes.html\n"
        f"- Salaires › Salaire annuel : « Salaire annuel moyen par temps de travail », « … par "
        f"indicateur sur la structure des salaires », « … par profession » — "
        f"{base}/salaires/salaire-annuel.html\n"
        f"- Revenus › Inégalité des revenus pour personnes âgées : « Ecart de pension entre les "
        f"femmes et les hommes (65+) », « Différences entre les sexes dans le rapport relatif "
        f"du revenu médian (65+) » — {base}/revenus/inegalite-des-revenus/"
        f"inegalite-des-revenus-pour-personnes-agees.html"
    )
