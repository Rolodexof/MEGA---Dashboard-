# Tableau de bord « Revenu » – version Streamlit

## Lancer le projet dans PyCharm

1. **Ouvrir le dossier** : *File › Open…* puis choisir le dossier `streamlit_revenu`.
2. **Créer un environnement virtuel** : *Settings › Project › Python Interpreter › Add Interpreter › Virtualenv* (Python 3.10 ou plus récent).
3. **Installer les paquets** : ouvrir le terminal de PyCharm (en bas) et taper
   ```
   pip install -r requirements.txt
   ```
4. **Lancer l'application** dans ce même terminal :
   ```
   streamlit run app.py
   ```
   Le navigateur s'ouvre sur http://localhost:8501. Chaque fois que `app.py` est enregistré, cliquer sur « Rerun » en haut à droite de la page (ou activer « Always rerun »).

Facultatif – lancer avec le bouton ▶ de PyCharm : *Run › Edit Configurations › + › Python*, choisir **module** `streamlit` (au lieu de *script*) et mettre `run app.py` dans *Parameters*.

## Structure

```
streamlit_revenu/
├── app.py              # tout le tableau de bord
├── requirements.txt    # streamlit, pandas, plotly
└── data/               # copies des tableaux du domaine « Revenu » (mega.public.lu)
    ├── ecart_horaire.csv
    ├── ecart_global.csv
    ├── pension.csv
    ├── propriete.csv
    ├── secteurs.csv
    ├── age.csv
    ├── salaires_annuels.csv
    └── personnes_seules.csv
```

## Mettre à jour les données

Remplacer les valeurs dans les fichiers CSV de `data/` (mêmes noms de colonnes) : tous les chiffres, titres et graphiques se recalculent au prochain lancement. Les calculs « pour 100 € » sont faits dans la fonction `load()` de `app.py`.

## Couleurs

Les couleurs du logo sont définies en haut de `app.py` (`VIOLET` = femmes, `TURQUOISE` = hommes / référence 100 €, etc.).
