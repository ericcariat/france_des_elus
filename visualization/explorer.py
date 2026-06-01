"""
Explorateur : table filtrable des élus avec recherche par nom, prénom ou commune.
"""

import streamlit as st

from config.settings import COL_COMMUNE, COL_NOM, COL_PRENOM

# Limite d'affichage pour garder l'interface réactive sur les gros datasets
MAX_ROWS = 2000


def display_explorer(df) -> None:
    """Affiche la table filtrable et la recherche textuelle."""
    if df.empty:
        st.warning("Aucune donnée à explorer.")
        return

    recherche = st.text_input("Recherche (nom, prénom ou commune)")
    resultat = df

    if recherche:
        terme = recherche.strip()
        masque = False
        for col in (COL_NOM, COL_PRENOM, COL_COMMUNE):
            if col in resultat.columns:
                masque = masque | resultat[col].fillna("").str.contains(
                    terme, case=False, na=False
                )
        resultat = resultat[masque]

    total = len(resultat)
    st.write(f"{total:,} élu(s) correspondant(s).".replace(",", " "))

    apercu = resultat.head(MAX_ROWS)
    if total > MAX_ROWS:
        st.caption(f"Affichage des {MAX_ROWS} premières lignes.")
    st.dataframe(apercu, use_container_width=True, height=480)

    st.download_button(
        "Télécharger le résultat (CSV)",
        data=resultat.to_csv(index=False).encode("utf-8"),
        file_name="rne_export.csv",
        mime="text/csv",
    )
