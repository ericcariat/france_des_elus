"""
Application Streamlit du Répertoire National des Élus (RNE).
Sidebar avec un sélecteur d'indicateurs + onglets
Carte / 3D / Départements les plus… / Explorer.
Lancement : streamlit run app.py
"""

import streamlit as st

from config.settings import (
    APP_DESCRIPTION,
    APP_TITLE,
    COL_AGE,
    COL_SEXE,
    INDICATORS,
)
from data.loader import (
    aggregate_by_department,
    aggregate_by_region,
    load_all_elus,
    load_elus,
)
from visualization.deck3d import display_deck
from visualization.explorer import display_explorer
from visualization.map import display_choropleth
from visualization.rankings import (
    display_kpi_cards,
    display_region_ranking,
    display_top_bottom,
)


# Choix de dataset -> fonction de chargement
DATASETS = {
    "Tous": load_all_elus,
    "Maires": lambda: load_elus("maires"),
    "Conseillers municipaux": lambda: load_elus("conseillers_municipaux"),
    "Conseillers départementaux": lambda: load_elus("conseillers_departementaux"),
}


def setup_page() -> None:
    """Configuration globale de la page Streamlit."""
    st.set_page_config(
        page_title="RNE — Carte des élus",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def display_metrics(df) -> None:
    """Affiche les indicateurs clés en haut de page."""
    c1, c2, c3 = st.columns(3)
    c1.metric("Nombre d'élus", f"{len(df):,}".replace(",", " "))
    if COL_SEXE in df.columns and len(df):
        c2.metric("Part de femmes", f"{df['is_femme'].mean() * 100:.1f} %")
    else:
        c2.metric("Part de femmes", "n/a")
    if COL_AGE in df.columns and df[COL_AGE].notna().any():
        c3.metric("Âge moyen", f"{df[COL_AGE].mean():.1f} ans")
    else:
        c3.metric("Âge moyen", "n/a")


def main() -> None:
    """Orchestre le chargement et l'affichage de l'interface."""
    setup_page()
    st.title(APP_TITLE)

    # La phrase d'accroche sert de prompt au sélecteur d'indicateur (label masqué)
    st.sidebar.markdown(APP_DESCRIPTION)
    indicateur = st.sidebar.selectbox(
        "Indicateur", list(INDICATORS.keys()), label_visibility="visible"
    )
    choix = st.sidebar.selectbox("Type d'élus", list(DATASETS.keys()), index=1)

    with st.spinner("Chargement des données du RNE…"):
        df = DATASETS[choix]()

    if df.empty:
        st.warning("Aucune donnée disponible")
        return

    agg = aggregate_by_department(df)
    agg_region = aggregate_by_region(df)

    display_metrics(df)

    tab_carte, tab_3d, tab_top, tab_explorer = st.tabs(
        ["Carte", "3D", "Départements les plus…", "Explorer"]
    )

    with tab_carte:
        st.subheader(f"Carte — {indicateur}")
        display_choropleth(agg, indicateur)

    with tab_3d:
        st.subheader(f"Vue 3D — {indicateur}")
        display_deck(agg, indicateur)

    with tab_top:
        st.subheader("Départements les plus…")
        display_kpi_cards(agg)
        st.divider()
        display_top_bottom(agg, indicateur)
        st.divider()
        display_region_ranking(agg_region, indicateur)

    with tab_explorer:
        st.subheader("Explorer les élus")
        display_explorer(df)


if __name__ == "__main__":
    main()
