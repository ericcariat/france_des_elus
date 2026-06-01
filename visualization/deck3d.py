"""
Vue cartographique de l'indicateur par département (centroïdes du GeoJSON).
Deux rendus au choix : colonnes 3D accentuées ou bulles proportionnelles.
"""

import pydeck as pdk
import streamlit as st

from config.settings import COL_DEPT_CODE, COL_DEPT_LABEL, INDICATORS
from data.loader import department_centroids


def display_deck(agg, indicator_label: str) -> None:
    """Affiche la carte 3D / bulles selon le rendu choisi."""
    if agg.empty:
        st.warning("Aucune donnée pour la vue 3D.")
        return

    centroids = department_centroids()
    if centroids.empty:
        st.warning("Centroïdes des départements indisponibles.")
        return

    meta = INDICATORS[indicator_label]
    col = meta["col"]

    data = agg.merge(centroids, on=COL_DEPT_CODE, how="inner").dropna(subset=[col])
    if data.empty:
        st.warning("Aucun département géolocalisable pour cet indicateur.")
        return

    # Normalisation 0..1 de l'indicateur (hauteur, rayon et couleur)
    vmin, vmax = data[col].min(), data[col].max()
    span = (vmax - vmin) or 1.0
    norm = (data[col] - vmin) / span

    data = data.assign(
        value=data[col].round(1),
        departement=data[COL_DEPT_LABEL],
        norm=norm,
        color_r=(40 + 215 * norm).round().astype(int),
        color_g=(60 + 120 * (1 - norm)).round().astype(int),
        color_b=(180 * (1 - norm)).round().astype(int),
    )

    rendu = st.radio(
        "Rendu",
        ["Bulles proportionnelles", "Colonnes 3D"],
        horizontal=True,
        help="Les bulles rendent la magnitude plus lisible ; les colonnes "
        "donnent du relief.",
    )

    tooltip = {
        "html": (
            "<b>{departement}</b><br/>"
            f"{indicator_label} : {{value}} {meta['unit']}<br/>"
            "Nombre d'élus : {nb_elus}<br/>"
            "Femmes : {pct_femmes} %<br/>"
            "Âge moyen : {age_moyen} ans"
        ),
        "style": {"backgroundColor": "black", "color": "white"},
    }

    if rendu == "Colonnes 3D":
        deck = _columns_deck(data, tooltip)
        legende = "Hauteur et couleur ∝ indicateur."
    else:
        deck = _bubbles_deck(data, tooltip)
        legende = "Rayon et couleur ∝ indicateur."

    st.pydeck_chart(deck, use_container_width=True)
    st.caption(
        f"{legende} « {indicator_label} ». Métropole uniquement "
        "(centroïdes du fond simplifié)."
    )


def _columns_deck(data, tooltip):
    """Colonnes 3D accentuées, vue inclinée pour percevoir les hauteurs."""
    data = data.assign(elevation=(data["norm"] * 350000).round())
    layer = pdk.Layer(
        "ColumnLayer",
        data=data,
        get_position="[lon, lat]",
        get_elevation="elevation",
        elevation_scale=1,
        radius=8000,
        get_fill_color="[color_r, color_g, color_b, 220]",
        pickable=True,
        auto_highlight=True,
    )
    view_state = pdk.ViewState(
        latitude=45.6, longitude=2.5, zoom=4.7, pitch=55, bearing=-8
    )
    return pdk.Deck(
        map_provider="carto",
        map_style="light",
        initial_view_state=view_state,
        layers=[layer],
        tooltip=tooltip,
    )


def _bubbles_deck(data, tooltip):
    """Bulles 2D dont le rayon est proportionnel à l'indicateur."""
    data = data.assign(radius=(6000 + data["norm"] * 48000).round())
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=data,
        get_position="[lon, lat]",
        get_radius="radius",
        get_fill_color="[color_r, color_g, color_b, 200]",
        get_line_color=[40, 40, 40, 160],
        line_width_min_pixels=1,
        stroked=True,
        pickable=True,
        auto_highlight=True,
        radius_min_pixels=3,
        radius_max_pixels=60,
    )
    view_state = pdk.ViewState(
        latitude=46.6, longitude=2.5, zoom=4.6, pitch=0, bearing=0
    )
    return pdk.Deck(
        map_provider="carto",
        map_style="light",
        initial_view_state=view_state,
        layers=[layer],
        tooltip=tooltip,
    )
