"""
Classements « Département le plus… » : cartes KPI, bar charts Top/Bottom 10
et palmarès régional.
"""

import plotly.express as px
import streamlit as st

from config.settings import (
    COL_DEPT_LABEL,
    COL_REGION,
    INDICATORS,
    KPI_CARDS,
    MIN_ELUS_CLASSEMENT,
)


def display_kpi_cards(agg) -> None:
    """Affiche les cartes KPI « Département le plus… »."""
    eligibles = agg[agg["nb_elus"] >= MIN_ELUS_CLASSEMENT]
    if eligibles.empty:
        st.info("Pas assez d'élus par département pour un classement.")
        return

    st.caption(
        f"Départements d'au moins {MIN_ELUS_CLASSEMENT} élus (après filtrage)."
    )
    cols = st.columns(3)
    for i, (titre, col, sens, label_val, unite) in enumerate(KPI_CARDS):
        idx = eligibles[col].idxmax() if sens == "max" else eligibles[col].idxmin()
        ligne = eligibles.loc[idx]
        valeur = f"{ligne[col]:.1f} {unite}"
        cols[i % 3].metric(
            label=titre,
            value=ligne[COL_DEPT_LABEL],
            delta=f"{valeur} · {int(ligne['nb_elus'])} élus · {label_val}",
            delta_color="off",
        )


def display_top_bottom(agg, indicator_label: str, n: int = 10) -> None:
    """Affiche les bar charts Top N et Bottom N pour l'indicateur choisi."""
    eligibles = agg[agg["nb_elus"] >= MIN_ELUS_CLASSEMENT]
    if eligibles.empty:
        st.info("Pas assez de données pour le classement.")
        return

    meta = INDICATORS[indicator_label]
    col = meta["col"]
    top = eligibles.nlargest(n, col)
    bottom = eligibles.nsmallest(n, col)

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            _bar(top, col, f"Top {n} — {indicator_label}", meta),
            use_container_width=True,
        )
    with c2:
        st.plotly_chart(
            _bar(bottom, col, f"Bottom {n} — {indicator_label}", meta),
            use_container_width=True,
        )


def display_region_ranking(agg_region, indicator_label: str) -> None:
    """Affiche le classement des régions pour l'indicateur choisi."""
    if agg_region.empty:
        st.info("Données régionales indisponibles.")
        return

    meta = INDICATORS[indicator_label]
    col = meta["col"]
    if col not in agg_region.columns:
        st.info(f"L'indicateur « {indicator_label} » n'est pas calculé par région.")
        return

    data = agg_region.sort_values(col)
    fig = px.bar(
        data,
        x=col,
        y=COL_REGION,
        orientation="h",
        title=f"Régions — {indicator_label}",
        color=col,
        color_continuous_scale=meta["scale"],
        text=data[col].map(lambda v: f"{v:.1f}"),
    )
    fig.update_layout(yaxis_title="", coloraxis_showscale=False, height=520)
    st.plotly_chart(fig, use_container_width=True)


def _bar(data, col, title, meta):
    """Construit un bar chart horizontal trié pour un classement."""
    data = data.sort_values(col)
    fig = px.bar(
        data,
        x=col,
        y=COL_DEPT_LABEL,
        orientation="h",
        title=title,
        color=col,
        color_continuous_scale=meta["scale"],
        text=data[col].map(lambda v: f"{v:.1f}"),
    )
    fig.update_layout(
        yaxis_title="",
        xaxis_title=f"{meta['unit']}",
        coloraxis_showscale=False,
        height=440,
    )
    return fig
