"""
VARIANTE MIXTE : « pour 100 € » pour les indicateurs 1 à 4 et 8 ; écart centré sur la parité
pour les graphiques par secteur (5) et par âge (7)
Tableau de bord « Revenu » – écarts de revenus entre femmes et hommes au Luxembourg
Prototype Streamlit.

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

ICONE = Path(__file__).parent / "assets" / "icone.png"  # icône de l'Observatoire

st.set_page_config(
    page_title="Revenu : Indicateurs",
    page_icon=str(ICONE) if ICONE.exists() else "📊",
    layout="wide",
)

DATA = Path(__file__).parent / "data"

# Couleurs du logo de l'Observatoire
VIOLET = "#5400EA"     # femmes
TURQUOISE = "#00A3A1"  # hommes / parité (100 €)
MAGENTA = "#FF0164"    # écarts / propriété publique
CORAIL = "#FF6E4F"     # propriété privée
GRIS = "#B8B8B8"       # moyenne / référence neutre
VERT = "#5DBB46"       # couleur du domaine « Revenu » sur mega.public.lu
VERT_CLAIR = "#EAF6E6" # fond vert très clair (lignes de tableau du site)
GRIS_FOND = "#F5F4F7"  # bandeau gris du site (fil d'Ariane, encadrés)
TEXTE = "#333333"
MUET = "#5C5C5C"

NBSP = " "
NNBSP = " "

PARITE = "Parité (écart de 0 %)"
PARITE_100 = "Parité (100 €)"
C_HOMMES = TURQUOISE  # écart en faveur des hommes
C_FEMMES = VIOLET     # écart en faveur des femmes

# Hauteur fixe des cadres présentés côte à côte (en pixels).
# Si une barre de défilement apparaît dans un cadre, augmenter la valeur.
# (La hauteur des cadres « Où ? » est calculée selon le nombre de secteurs.)
HAUTEUR_QUAND = 720
GRAPH_QUAND_DROITE = 240  # graphique « salaire annuel »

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
    .note { font-size: 0.85rem; margin: 0.3rem 0; }
    .st-key-vitrine [data-testid="stMetricValue"] { color: #5400EA; }
    .who { font-size: 0.85rem !important; color: #5C5C5C; margin: -0.6rem 0 0.4rem; }
    .who .fem { color: #5400EA; }
    .who .hom { color: #00A3A1; }
    .who .par { color: #00A3A1; margin-left: 0.3rem; }
    .vnote { line-height: 1.5; min-height: 7.5em; margin-bottom: 0.6rem !important; }  /* 5 lignes : même hauteur et même espace pour les 3 cartes */
    .cap { font-size: 0.8rem; color: #5C5C5C; margin: 0.4rem 0 0; }
    .cmp-head { display: flex; justify-content: space-between; align-items: baseline;
                gap: 0.5rem; margin-top: 0.6rem; }
    .cmp-label { font-weight: 600; }
    .detail { font-size: 0.8rem !important; color: #5C5C5C; margin: 0 0 0.25rem; line-height: 1.45; }
    .detail-sum { margin-top: 0.6rem; }
    table.mini { width: 100%; border-collapse: collapse; font-size: 0.8rem; color: #5C5C5C;
                 margin: 0.2rem 0 0.4rem; }
    table.mini th { text-align: right; font-weight: 600; color: #111111; padding: 0.25rem 0.4rem;
                    border-bottom: 1px solid #5DBB46; }
    table.mini th:first-child, table.mini td:first-child { text-align: left; padding-left: 0; }
    table.mini td { text-align: right; padding: 0.25rem 0.4rem; border-bottom: 1px solid #EEEEEE;
                    white-space: nowrap; }
    table.mini td:first-child { white-space: normal; }
    .legend { font-size: 0.8rem; color: #5C5C5C; display: flex; flex-wrap: wrap;
              gap: 1rem; margin: 0.2rem 0 0.4rem; }
    .sw { display: inline-block; width: 10px; height: 10px; border-radius: 2px;
          margin-right: 6px; vertical-align: middle; }
    .swl { display: inline-block; width: 0; height: 12px; margin-right: 6px;
           border-left: 2px dashed; vertical-align: middle; }
    .src { font-size: 0.68rem; line-height: 1.4; margin: 0.2rem 0 0.8rem; padding: 0;
           opacity: 0.75; }
    .src summary { cursor: pointer; list-style: none; padding: 0; margin: 0; }
    .src summary::-webkit-details-marker { display: none; }
    .src summary::after { content: " ✦"; color: #5400EA; }
    .src[open] summary { margin-bottom: 0.25rem; }
    .src p { margin: 0 0 0.2rem; padding: 0; }
    .src b { font-weight: 600; }
    .src a { color: inherit; }
    /* Identité visuelle du site mega.public.lu */
    .crumb { background: #F5F4F7; padding: 0.7rem 1.5rem; font-size: 0.9rem; margin-bottom: 1.2rem; }
    .crumb { display: flex; align-items: center; }
    .crumb .spark { color: #5400EA; margin: 0 0.6rem; }
    .crumb-icon { height: 1.8rem; width: auto; }
    .domain-bar { height: 4px; background: #5DBB46; width: 5rem; margin: -0.6rem 0 1.4rem; }
    .keymsg { background: #F5F4F7; border-left: 4px solid #5DBB46; padding: 1rem 1.5rem;
              margin: 0.5rem 0 1.2rem; font-size: 1.3rem; font-weight: 600;
              line-height: 1.4; }
    .keymsg small { display: block; font-size: 0.8rem; font-weight: 400; color: #5C5C5C;
                    text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.3rem; }
    h3.sec { font-weight: 700; margin-top: 1.5rem; }
    h3.sec .spark { color: #5DBB46; margin-right: 0.35rem; }
    [class*="st-key-box"] { border: 2px solid #5DBB46 !important; background: #FFFFFF; }
    .st-key-vitrine { background: #EAF6E6; padding: 0.5rem 1.5rem 1.5rem; margin: 0.5rem 0 1rem; }
    .st-key-vitrine h3.sec { margin-top: 0.8rem; }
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


_box_n = 0


def box(height=None):
    """Cadre bordé, repérable par le CSS (classe st-key-box…)."""
    global _box_n
    _box_n += 1
    if height:
        return st.container(border=True, height=height, key=f"box{_box_n}")
    return st.container(border=True, key=f"box{_box_n}")


def section(title: str) -> None:
    """Titre de section précédé de l'étoile ✦ du site de l'Observatoire."""
    st.markdown(f'<h3 class="sec"><span class="spark">✦</span>{title}</h3>', unsafe_allow_html=True)


MEGA = "https://mega.public.lu/fr/observatoire-egalite/revenu"
PAGES = {
    "ecart": f"{MEGA}/salaires/ecart-remuneration-hommes-femmes.html",
    "annuel": f"{MEGA}/salaires/salaire-annuel.html",
    "agees": f"{MEGA}/revenus/inegalite-des-revenus/inegalite-des-revenus-pour-personnes-agees.html",
}


def source_note(sources, note=None, target=st) -> None:
    """Pied de graphique : producteur (code), « intitulé du tableau » ↗.

    sources = [(producteur, code, page, intitulé exact du tableau), ...]
    Le lien ↗ renvoie à la page correspondante de l'Observatoire.
    """
    parts = []
    for producer, code, page, title in sources:
        url = PAGES[page]
        link = f'« {title} » <a href="{url}" target="_blank">↗</a>'
        if producer == "idem":  # même producteur : seul l'intitulé change
            parts.append(link)
            continue
        code_txt = f" ({code})" if code else ""
        parts.append(f"{producer}{code_txt}, {link}")
    html = "<p><b>Source :</b> " + " ; ".join(parts) + ".</p>"
    if note:
        html += f"<p><b>Note :</b> {note}</p>"
    target.markdown(
        f'<details class="src"><summary>Source et note</summary>{html}</details>',
        unsafe_allow_html=True,
    )


SCOPE = "Industrie, construction et services, hors administration publique."

# ---------------------------------------------------------------------------
# Données
# ---------------------------------------------------------------------------


@st.cache_data
def load():
    d = {name: pd.read_csv(DATA / f"{name}.csv") for name in [
        "ecart_horaire", "ecart_global", "pension", "propriete",
        "secteurs", "age", "salaires_annuels", "personnes_seules",
    ]}
    # Construction : ajoutée si absente du fichier (Eurostat earn_gr_gpgr2, 2024 provisoire,
    # écart de −11,8 % publié sur mega.public.lu). À supprimer une fois la ligne dans secteurs.csv.
    sec = d["secteurs"]
    if "construction" not in set(sec["id"]):
        d["secteurs"] = pd.concat(
            [sec, pd.DataFrame([{"id": "construction", "secteur": "Construction", "ecart": -11.8}])],
            ignore_index=True,
        )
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
    fig.add_hline(y=0, line=dict(color=TURQUOISE, dash="dash", width=2))  # parité, comme ailleurs
    fig.add_trace(go.Scatter(
        x=df["annee"], y=df[field], mode="lines+markers",
        line=dict(color=VIOLET, width=2), marker=dict(size=5, color=VIOLET),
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


def line_chart(series, ref, ref_color, fmt, y_suffix, height=280) -> go.Figure:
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
    fig.update_layout(**BASE_LAYOUT, height=height, margin=dict(l=10, r=10, t=10, b=30))
    fig.update_xaxes(showgrid=False, tickformat="d", dtick=None)
    fig.update_yaxes(showgrid=False, ticksuffix=y_suffix, zeroline=False)
    return fig


def bars100(labels, values, colors, height=None, hover=None) -> go.Figure:
    xmax = max(110, max(values) * 1.06)
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h", marker_color=colors,
        text=[eur(v) for v in values], textposition="outside", cliponaxis=False,
        customdata=hover or [""] * len(values),
        hovertemplate=("%{y} : %{x:.2f} €<br>%{customdata}<extra></extra>" if hover
                       else "%{y} : %{x:.2f} €<extra></extra>"),
    ))
    fig.add_vline(x=100, line=dict(color=TURQUOISE, dash="dash", width=2))
    fig.update_layout(**BASE_LAYOUT, height=height or 60 + 42 * len(labels),
                      margin=dict(l=10, r=60, t=10, b=10), bargap=0.35)
    fig.update_xaxes(range=[0, xmax], visible=False)
    fig.update_yaxes(autorange="reversed", ticksuffix="  ")
    return fig


def sens(g: float) -> str:
    """« 6,9 % en faveur des hommes » / « 4,9 % en faveur des femmes »."""
    return f"{pct(abs(g))} en faveur des {'hommes' if g > 0 else 'femmes'}"


LEG_GAP = [("sw", VIOLET, "En faveur des femmes"), ("sw", TURQUOISE, "En faveur des hommes"),
           ("line", "#333333", "Parité (0 %)")]


def bars_gap(labels, gaps, height=None, hover=None, neutral=None) -> go.Figure:
    """Barres divergentes autour de la parité (0 %).
    À droite : écart en faveur des hommes ; à gauche : en faveur des femmes."""
    neutral = neutral or []
    colors = [GRIS if i in neutral else (C_HOMMES if g > 0 else C_FEMMES)
              for i, g in enumerate(gaps)]
    lim = max(abs(g) for g in gaps) * 1.35 + 2
    fig = go.Figure(go.Bar(
        x=gaps, y=labels, orientation="h", marker_color=colors,
        text=[pct(g) for g in gaps], textposition="outside", cliponaxis=False,
        customdata=hover or [""] * len(gaps),
        hovertemplate=("%{y} : écart de %{x:.1f} %<br>%{customdata}<extra></extra>" if hover
                       else "%{y} : écart de %{x:.1f} %<extra></extra>"),
    ))
    fig.add_vline(x=0, line=dict(color=TEXTE, dash="dash", width=2))
    # Étiquettes collées de part et d'autre de la ligne de parité : elles ne peuvent pas se chevaucher
    for anchor, shift, txt, col in [("right", -8, "← en faveur des femmes", C_FEMMES),
                                    ("left", 8, "en faveur des hommes →", C_HOMMES)]:
        fig.add_annotation(x=0, y=1.0, yref="paper", yanchor="bottom", xanchor=anchor, xshift=shift,
                           text=txt, showarrow=False, font=dict(color=col, size=12))
    fig.update_layout(**BASE_LAYOUT, height=height or 80 + 42 * len(labels),
                      margin=dict(l=10, r=20, t=30, b=10), bargap=0.35)
    fig.update_xaxes(range=[-lim, lim], visible=False)
    fig.update_yaxes(autorange="reversed", ticksuffix="  ")
    return fig


def vitrine_bar(value: float) -> go.Figure:
    """Barre des femmes (violet) sur un fond gris allant jusqu'à la parité (100 €)."""
    fig = go.Figure()
    fig.add_trace(go.Bar(x=[100], y=[""], orientation="h", marker_color="#E6E6E6", width=0.55,
                         hoverinfo="skip"))
    fig.add_trace(go.Bar(x=[value], y=[""], orientation="h", marker_color=VIOLET, width=0.55,
                         hovertemplate="Femmes : %{x:.2f} € pour 100 €<extra></extra>"))
    fig.add_vline(x=100, line=dict(color=TURQUOISE, dash="dash", width=2))
    fig.update_layout(**BASE_LAYOUT, barmode="overlay", height=40, margin=dict(l=0, r=0, t=6, b=6))
    fig.update_xaxes(range=[0, 106], visible=False)
    fig.update_yaxes(visible=False)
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

LOGO = Path(__file__).parent / "assets" / "logo.png"
if LOGO.exists():
    st.image(str(LOGO), width=220)
import base64

icone_html = ""
if ICONE.exists():
    b64 = base64.b64encode(ICONE.read_bytes()).decode()
    icone_html = f'<img src="data:image/png;base64,{b64}" alt="" class="crumb-icon">'
st.markdown(
    f'<div class="crumb">{icone_html}<span class="spark">✦</span>'
    'Observatoire de l’égalité entre les genres<span class="spark">✦</span>Revenu</div>',
    unsafe_allow_html=True,
)
st.title("Revenu : Indicateurs")
st.markdown('<div class="domain-bar"></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Vitrine
# ---------------------------------------------------------------------------

st.markdown(
    '<div class="keymsg"><small>Message clé</small>Un salaire horaire quasi égal ne suffit pas '
    'à garantir des revenus égaux sur l’année et à la retraite</div>',
    unsafe_allow_html=True,
)
st.markdown(
    f'<p class="lede">Pour 100 € gagnés par heure par un homme, une femme gagne en moyenne '
    f'<b>{eur(vitrine["horaire"])}</b> ({int(h_last["annee"])}), comparé à <b>88,90 €</b> dans l’Union '
    f'européenne (Eurostat). Ce constat doit cependant être nuancé, car l’écart est nettement plus '
    f'élevé lorsque l’on considère les revenus annuels et les pensions.</p>',
    unsafe_allow_html=True,
)

st.markdown(
    '<p class="lede">Le tableau de bord part de ce constat et s’organise autour de trois questions : '
    'où, quand et chez quels groupes l’écart de revenus entre femmes et hommes apparaît-il ? '
    'Il s’inscrit dans la continuité de la '
    '<a href="https://mega.public.lu/fr/publications/observatoire/factsheet-gpg.html" target="_blank">'
    'Factsheet n° 3 (2026)</a>, centrée sur l’écart de rémunération, '
    'et l’élargit à l’ensemble du parcours de vie et aux ménages.</p>',
    unsafe_allow_html=True,
)

with st.container(key="vitrine"):
    section("Trois indicateurs en vitrine : à l’heure, sur l’année et à la retraite")
    st.markdown(
        '<p class="sub">Ces trois indicateurs montrent l’écart à trois moments du parcours de vie : '
        'par heure travaillée, sur l’année et à la retraite. Le graphique sous chaque montant montre '
        'l’évolution de l’écart dans le temps : lorsque la courbe passe sous la ligne pointillée, '
        'les femmes perçoivent plus que les hommes. Les montants indiquent ce que perçoivent les '
        'femmes pour 100 € perçus par les hommes, calculés à partir des écarts publiés.</p>',
        unsafe_allow_html=True,
    )

    all_gaps = pd.concat([D["ecart_horaire"]["ecart"], D["ecart_global"]["ecart"], D["pension"]["moyen"]])
    y_range = [min(0, all_gaps.min()) - 3, all_gaps.max() + 8]

    CARDS = [
        dict(
            label="Salaire horaire",
            help="Écart non ajusté : différence brute entre le salaire horaire moyen des hommes "
                 "et celui des femmes, sans tenir compte du métier, du secteur ou de l'expérience.",
            value=vitrine["horaire"],
            note="Quasi-parité : depuis 2021 (écart de −0,2 %), les femmes perçoivent un peu plus que les hommes "
                 "par heure travaillée.",
            cap="Évolution de l'écart, 2014–2024",
            df=D["ecart_horaire"], field="ecart",
            src=[("Eurostat", "earn_gr_gpgr", "ecart", "Ecart de rémunération entre hommes et femmes")],
            src_note=f"{SCOPE} 2023 et 2024 : données provisoires.",
        ),
        dict(
            label="Revenus du travail sur l'année",
            help="Écart global de revenus du travail : combine trois éléments, le salaire horaire, "
                 "le nombre d'heures payées et la part de femmes et d'hommes qui ont un emploi.",
            value=vitrine["annuel"],
            note="L’écart s’est réduit entre 2010 et 2018 (de 38,4 % à 23,2 %), mais reste important. "
                 "Aucune donnée plus récente n’est disponible à ce jour.",
            cap="Évolution de l'écart, 2010–2018",
            df=D["ecart_global"], field="ecart",
            src=[("STATEC / Eurostat", "teqges01", "ecart", "Ecart global de revenus du travail")],
            src_note=f"{SCOPE} Tient compte du salaire horaire, des heures payées et du taux d'emploi.",
        ),
        dict(
            label="Pension (65 ans et plus)",
            help="Écart de pension moyen : différence entre le montant moyen brut de pension des femmes "
                 "et celui des hommes de 65 ans et plus, en %. La pension comprend les prestations de "
                 "vieillesse, les pensions de survie et les retraites de régimes privés individuels.",
            value=vitrine["pension"],
            note="L'écart s'est réduit entre 2022 et 2025 (de 37,9 % à 31,2 %), mais les pensions des femmes "
                 "restent inférieures de près d'un tiers à celles des hommes.",
            cap="Évolution de l'écart, 2019–2025",
            df=D["pension"], field="moyen",
            src=[("STATEC / Eurostat, EU-SILC", "ilc_pnp13", "agees",
                  "Ecart de pension entre les femmes et les hommes (65+)")],
            src_note="Pension brute moyenne. Ruptures de série en 2020, 2021, 2022 et 2025 : "
                     "comparaisons dans le temps à lire avec prudence.",
        ),
    ]

    for col, c in zip(st.columns(3), CARDS):
        with col:
            box_, below = box(), st.container()
        with box_:
            st.metric(c["label"], eur(c["value"]), help=c["help"])
            # Précise à qui correspond le montant (violet = femmes, comme dans les graphiques suivants)
            st.markdown(
                '<p class="who">perçus par les <b class="fem">femmes</b> pour 100 € perçus par '
                'les <b class="hom">hommes</b></p>',
                unsafe_allow_html=True,
            )
            st.markdown(f'<p class="note vnote">{c["note"]}</p><p class="cap">{c["cap"]}</p>',
                        unsafe_allow_html=True)
            st.plotly_chart(sparkline(c["df"], c["field"], y_range),
                            width="stretch", config=PLOTLY_CONFIG)
            source_note(c["src"], c["src_note"], target=below)

st.markdown(
    '<p class="bridge">Le salaire horaire est donc proche de la parité, mais l’écart est plus élevé '
    'sur l’année et à la retraite. Les sections suivantes examinent où, quand et chez quels groupes '
    'cet écart apparaît. Les graphiques par secteur et par âge montrent l’écart en % autour de la '
    'parité (0 %) : une barre orientée vers la droite signale un écart en faveur des hommes, une '
    'barre vers la gauche un écart en faveur des femmes. Les autres graphiques conservent la '
    'lecture « pour 100 € ».</p>',
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Où ?
# ---------------------------------------------------------------------------

section("Où ? Une moyenne nationale proche de l'égalité, qui masque des réalités opposées")
st.markdown(
    '<p class="sub">L’écart de salaire horaire varie fortement d’un secteur à l’autre. Il est en '
    "faveur des hommes dans la plupart des secteurs, mais en faveur des femmes dans quelques-uns, "
    "comme la construction ou l’enseignement. La moyenne nationale, proche de zéro, recouvre donc des situations "
    "très différentes.</p>",
    unsafe_allow_html=True,
)

prop = D["propriete"]
prive22 = prop[(prop["type"] == "Propriété privée") & (prop["annee"] == 2022)]["ecart"].iloc[0]
public22 = prop[(prop["type"] == "Propriété publique") & (prop["annee"] == 2022)]["ecart"].iloc[0]
sect = D["secteurs"].sort_values("ecart", ascending=False)
spec = sect.loc[sect["id"] == "specialisees", "ecart"].iloc[0]
ens = sect.loc[sect["id"] == "enseignement", "ecart"].iloc[0]
GRAPH_OU = max(300, 60 + 42 * len(sect))  # hauteur des deux graphiques « Où ? »
HAUTEUR_OU = GRAPH_OU + 250

c1, c2 = st.columns(2)
with c1:
    box_, below = box(HAUTEUR_OU), st.container()
with box_:
    st.markdown(f"**Pour 100 € perçus par les hommes, les femmes perçoivent {eur(100 - prive22)} "
                f"dans le privé, contre {eur(100 - public22)} dans le public (2022)**")
    st.caption(
        "Salaire horaire des femmes pour 100 € perçus par les hommes, selon que l'entreprise "
        "est sous contrôle public ou privé.",
        help="Selon la classification d’Eurostat, la propriété publique désigne les entreprises "
             "sous contrôle économique public. Le champ couvre les sections B à S de la NACE Rév. 2, "
             "hors section O (administration publique, défense et sécurité sociale obligatoire).",
    )
    st.markdown(legend([("sw", MAGENTA, "Propriété publique"), ("sw", CORAIL, "Propriété privée"),
                        ("line", TURQUOISE, PARITE_100)]), unsafe_allow_html=True)
    series = []
    for t, color in [("Propriété publique", MAGENTA), ("Propriété privée", CORAIL)]:
        s = prop[prop["type"] == t].sort_values("annee")
        series.append((t, color, s["annee"], s["pour100"], [""] * len(s)))
    fig = line_chart(series, 100, TURQUOISE, eur, " €", height=GRAPH_OU)
    fig.update_xaxes(tickvals=[2014, 2018, 2022])
    st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG)
    source_note(
        [("Eurostat", "earn_gr_gpgr2ct", "ecart",
          "Ecart de rémunération entre hommes et femmes, non ajusté, par type de propriété "
          "de l'activité économique")],
        f"{SCOPE}",
        target=below,
    )

with c2:
    box_, below = box(HAUTEUR_OU), st.container()
with box_:
    st.markdown(f"**L’écart atteint {sens(spec)} dans les activités spécialisées, alors qu’il "
                f"est de {sens(ens)} dans l’enseignement (2024)**")
    st.caption("Écart de salaire horaire entre femmes et hommes, par secteur (2024, provisoire).")
    st.markdown(legend(LEG_GAP + [("sw", GRIS, "Moyenne, tous secteurs")]),
                unsafe_allow_html=True)
    labels = ["Moyenne, tous secteurs" if i == "total" else s
              for i, s in zip(sect["id"], sect["secteur"])]
    neutral = [k for k, i in enumerate(sect["id"]) if i == "total"]
    st.plotly_chart(bars_gap(labels, list(sect["ecart"]), height=GRAPH_OU, neutral=neutral),
                    width="stretch", config=PLOTLY_CONFIG)
    source_note(
        [("Eurostat", "earn_gr_gpgr2", "ecart",
          "Ecart de rémunération entre hommes et femmes par activité de la NACE Rév. 2 (non ajusté)")],
        f"2024, données provisoires. La moyenne couvre l'{SCOPE[0].lower()}{SCOPE[1:]}",
        target=below,
    )

st.markdown(
    '<p class="bridge">Au-delà du secteur, l’écart varie aussi selon l’âge, le temps de travail, '
    "les primes et le niveau de poste.</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Quand ?
# ---------------------------------------------------------------------------

section("Quand ? L’écart varie selon l’âge, le temps de travail, les primes et le niveau de poste")
st.markdown(
    '<p class="sub">Les données par âge comparent des générations différentes en une même '
    "année : elles ne décrivent pas le parcours d'une même personne.</p>",
    unsafe_allow_html=True,
)

c1, c2 = st.columns(2)
with c1:
    box_, below = box(HAUTEUR_QUAND), st.container()
with box_:
    st.markdown("**Les femmes perçoivent plus que les hommes par heure travaillée jusqu’à 44 ans, "
                "puis moins à partir de 45 ans (2022)**")
    st.caption("Écart de salaire horaire entre femmes et hommes, par classe d'âge (2022).")
    st.markdown(legend(LEG_GAP), unsafe_allow_html=True)
    age = D["age"]
    st.plotly_chart(bars_gap(list(age["classe"]), list(age["ecart"]), height=HAUTEUR_QUAND - 230),
                    width="stretch", config=PLOTLY_CONFIG)
    source_note(
        [("Eurostat", "earn_gr_gpgr2ag", "ecart",
          "Ecart de rémunération entre hommes et femmes, non ajusté, par âge")],
        f"{SCOPE} Comparaison de générations différentes en 2022, pas d'un parcours individuel.",
        target=below,
    )

sa = D["salaires_annuels"].set_index("id")
# Libellé dans le graphique, puis texte détaillé avec les montants publiés (STATEC, 2022)
ROWS = [
    ("etp", "Salaire à temps plein (ETP)",
     "Salaire annuel moyen en équivalent temps plein"),
    ("effectif", "Salaire réellement perçu",
     "Salaire annuel moyen, sans conversion en temps plein"),
    ("primes", "Primes et bonus",
     "Bonus annuel moyen par salarié qui en perçoit un"),
    ("directeurs", "Postes de direction",
     "Directeurs, cadres de direction et gérants, salaire annuel moyen"),
]

with c2:
    box_, below = box(HAUTEUR_QUAND), st.container()
with box_:
    st.markdown("**Sur l’année, l’écart est plus élevé sur le salaire réellement perçu, "
                "les primes et aux postes de direction (2022)**")
    st.caption("Salaire annuel des femmes pour 100 € perçus par les hommes.")
    st.markdown(legend([("sw", VIOLET, "Femmes"), ("line", TURQUOISE, PARITE_100)]),
                unsafe_allow_html=True)
    st.plotly_chart(
        bars100([label for _, label, _ in ROWS], [sa.loc[rid, "pour100"] for rid, _, _ in ROWS],
                [VIOLET] * len(ROWS), height=GRAPH_QUAND_DROITE,
                hover=[f'Hommes {eur(sa.loc[rid, "hommes"], 0)} · Femmes {eur(sa.loc[rid, "femmes"], 0)}'
                       for rid, _, _ in ROWS]),
        width="stretch", config=PLOTLY_CONFIG,
    )
    rows_html = "".join(
        f'<tr><td><b>{label}</b><br>{detail}</td><td>{eur(sa.loc[rid, "hommes"], 0)}</td>'
        f'<td>{eur(sa.loc[rid, "femmes"], 0)}</td><td>{pct(sa.loc[rid, "ecart"])}</td></tr>'
        for rid, label, detail in ROWS
    )
    st.markdown(
        '<table class="mini"><thead><tr><th></th><th>Hommes</th><th>Femmes</th>'
        f'<th>Écart</th></tr></thead><tbody>{rows_html}</tbody></table>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="detail detail-sum">En équivalent temps plein, l’écart est de {pct(sa.loc["etp", "ecart"])}. '
        f'Sur le salaire réellement perçu, il atteint {pct(sa.loc["effectif", "ecart"])}, ce qui reflète '
        f'un nombre d’heures payées plus faible pour les femmes. Aux postes de direction, il est de '
        f'{pct(sa.loc["directeurs", "ecart"])} (contre {pct(sa.loc["directeurs_2010", "ecart"])} en 2010).</div>',
        unsafe_allow_html=True,
    )
    source_note(
        [("STATEC, enquête sur la structure des salaires 2022", None, "annuel",
          "Salaire annuel moyen par temps de travail"),
         ("idem", None, "annuel", "Salaire annuel moyen par indicateur sur la structure des salaires"),
         ("idem", None, "annuel", "Salaire annuel moyen par profession")],
        "Montants publiés en euros ; montants « pour 100 € » et écarts = calcul propre "
        "(salaire des femmes / salaire des hommes × 100). Primes : bonus moyen par salarié "
        "concerné (bonus réguliers non versés à chaque paie, liés à la productivité ou à la "
        "participation aux bénéfices). Entreprises de 10 salariés et plus.",
        target=below,
    )

st.markdown(
    '<p class="bridge">C’est à la retraite que l’écart est le plus élevé. La dernière section '
    "porte sur les personnes de 65 ans et plus qui vivent seules.</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Chez quels groupes ?
# ---------------------------------------------------------------------------

section("Chez quels groupes ? Les personnes âgées qui vivent seules")
st.markdown(
    '<p class="sub">Dans l’enquête EU-SILC, le revenu d’un ménage est attribué à parts égales à '
    "chacun de ses membres : les écarts entre femmes et hommes au sein d’un même ménage ne sont "
    "donc pas mesurés. Les comparaisons reflètent les différences entre ménages et sont les plus "
    "parlantes pour les personnes qui vivent seules.</p>",
    unsafe_allow_html=True,
)

ps = D["personnes_seules"].sort_values("annee")
ps25 = ps[ps["annee"] == 2025].iloc[0]
box_, below = box(), st.container()
with box_:
    st.markdown(f"**À 65 ans et plus, le revenu médian des femmes seules équivaut à "
                f"{eur(ps25['femmes100'], 0)} pour 100 € chez les moins de 65 ans, contre "
                f"{eur(ps25['hommes100'], 0)} pour les hommes seuls (2025)**")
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
    source_note(
        [("STATEC / Eurostat, EU-SILC", "ilc_pnp10", "agees",
          "Différences entre les sexes dans le rapport relatif du revenu médian (65+)")],
        "Type de ménage « Personne seule ». Rapport relatif × 100 (calcul propre). Ruptures de série "
        "en 2020, 2021, 2022 et 2025 : comparaisons dans le temps à lire avec prudence.",
        target=below,
    )

# ---------------------------------------------------------------------------
# Note de lecture et sources
# ---------------------------------------------------------------------------

with st.expander("Note de lecture"):
    st.markdown(
        "- « Pour 100 € perçus par un homme » = 100 − écart (vitrine, propriété publique/privée, "
        "salaire annuel). Au-dessus de 100 €, les "
        "femmes perçoivent plus.\n"
        "- Écart = (montant des hommes − montant des femmes) / montant des hommes, selon la "
        "définition d'Eurostat. Un écart positif signifie que les hommes perçoivent plus ; un écart "
        "négatif, que les femmes perçoivent plus.\n"
        "- Graphiques par secteur et par âge : la ligne pointillée marque la parité (0 %) : vers la droite, écart "
        "en faveur des hommes ; vers la gauche, en faveur des femmes.\n"
        "- Salaire horaire et revenus du travail : industrie, construction et services, hors "
        "administration publique.\n"
        "- Les années diffèrent selon les indicateurs : chacun affiche la dernière année "
        "disponible.\n"
        "- Toutes les données proviennent du domaine « Revenu » de l'Observatoire de "
        "l'égalité entre les genres (rubriques « Salaires » et « Revenus »). Le lien ↗ sous "
        "chaque graphique renvoie à la page correspondante."
    )
