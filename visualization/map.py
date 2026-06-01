"""
Carte choroplèthe départementale : colore chaque département selon l'indicateur
sélectionné, avec un tooltip détaillé.
"""

import plotly.express as px
import streamlit as st

from config.settings import (
    COL_DEPT_CODE,
    COL_DEPT_LABEL,
    GEOJSON_FEATURE_KEY,
    INDICATORS,
    MAP_CENTER,
    MAP_ZOOM,
    MIN_ELUS_CLASSEMENT,
)
from data.loader import load_departements_geojson


def _robust_range(agg, col):
    """Plage de couleur fondée sur les départements significatifs (P5–P95).

    Évite que les outliers à faible effectif (ex. Paris = 1 maire = 100 %)
    écrasent le contraste de la carte.
    """
    significatifs = agg.loc[agg["nb_elus"] >= MIN_ELUS_CLASSEMENT, col].dropna()
    if len(significatifs) < 5:
        significatifs = agg[col].dropna()
    if significatifs.empty:
        return None
    lo, hi = significatifs.quantile(0.05), significatifs.quantile(0.95)
    if lo == hi:
        return None
    return [round(float(lo), 1), round(float(hi), 1)]


def display_choropleth(agg, indicator_label: str) -> None:
    """Affiche la carte choroplèthe de l'indicateur choisi."""
    if agg.empty:
        st.warning("Aucune donnée à cartographier pour ce filtrage.")
        return

    geojson = load_departements_geojson()
    if not geojson:
        st.warning("Fond de carte indisponible.")
        return

    meta = INDICATORS[indicator_label]
    col = meta["col"]

    # custom_data dédoublonné (le « col » sélectionné peut déjà être présent)
    cd_cols = [
        COL_DEPT_LABEL, "nb_elus", "nb_femmes", "pct_femmes",
        "age_moyen", "age_median", "pct_plus_65",
    ]
    if col not in cd_cols:
        cd_cols.append(col)
    v = cd_cols.index(col)

    fig = px.choropleth_mapbox(
        agg,
        geojson=geojson,
        locations=COL_DEPT_CODE,
        featureidkey=GEOJSON_FEATURE_KEY,
        color=col,
        color_continuous_scale=meta["scale"],
        range_color=_robust_range(agg, col),
        hover_name=COL_DEPT_LABEL,
        custom_data=cd_cols,
        mapbox_style="carto-positron",
        center=MAP_CENTER,
        zoom=MAP_ZOOM,
        opacity=0.8,
        labels={col: f"{indicator_label} ({meta['unit']})"},
    )
    fig.update_traces(
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            f"{indicator_label} : %{{customdata[{v}]:.1f}} {meta['unit']}<br>"
            "Nombre d'élus : %{customdata[1]}<br>"
            "Femmes : %{customdata[2]} (%{customdata[3]:.1f} %)<br>"
            "Âge moyen : %{customdata[4]:.1f} ans · médian : %{customdata[5]:.1f}<br>"
            "Plus de 65 ans : %{customdata[6]:.1f} %"
            "<extra></extra>"
        )
    )
    fig.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0}, height=620)

    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "Échelle de couleur bornée aux percentiles 5–95 (départements ≥ "
        f"{MIN_ELUS_CLASSEMENT} élus) pour le contraste ; les valeurs extrêmes "
        "sont rabattues sur les bornes. Outre-mer non dessiné. Source : RNE."
    )
