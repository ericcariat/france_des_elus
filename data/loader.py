"""
Chargement des données du RNE : téléchargement, préparation (âge, ancienneté,
indicateurs dérivés) et agrégations par département / région.
"""

from io import StringIO

import pandas as pd
import requests
import streamlit as st

from config.settings import (
    CADRE_PATTERN,
    COL_AGE,
    COL_CSP,
    COL_DEBUT_FONCTION,
    COL_DEBUT_MANDAT,
    COL_DEPT_CODE,
    COL_DEPT_LABEL,
    COL_NAISSANCE,
    COL_NOM,
    COL_REGION,
    COL_SEXE,
    CODE_TO_REGION,
    DEFAULT_ELU_TYPE,
    ELUS_CONFIG,
    GEOJSON_DEPARTEMENTS_URL,
    RETRAITE_PATTERN,
)


@st.cache_data(ttl=3600, show_spinner=False)
def load_elus(elu_type: str = DEFAULT_ELU_TYPE) -> pd.DataFrame:
    """Charge et prépare les données d'un type d'élu (cache 1 h)."""
    if elu_type not in ELUS_CONFIG:
        st.error(f"Type d'élu inconnu : {elu_type}")
        return pd.DataFrame()

    url = ELUS_CONFIG[elu_type]["url"]
    try:
        response = requests.get(url, timeout=120)
        response.raise_for_status()
        content = response.content.decode("utf-8", errors="replace")
        df = pd.read_csv(StringIO(content), sep=";", dtype=str, low_memory=False)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Erreur lors du chargement des données : {exc}")
        return pd.DataFrame()

    df["Type d'élu"] = ELUS_CONFIG[elu_type]["label"]
    return prepare_elus_data(df)


@st.cache_data(ttl=3600, show_spinner=False)
def load_all_elus() -> pd.DataFrame:
    """Charge et concatène tous les types d'élus disponibles."""
    frames = [load_elus(key) for key in ELUS_CONFIG]
    frames = [f for f in frames if not f.empty]
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def prepare_elus_data(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les colonnes dérivées : âge, ancienneté, indicateurs, région."""
    if df.empty:
        return df

    # Code département sur 2 caractères (Corse et outre-mer laissés intacts)
    if COL_DEPT_CODE in df.columns:
        df[COL_DEPT_CODE] = df[COL_DEPT_CODE].astype(str).str.strip().str.zfill(2)

    today = pd.Timestamp.today()

    # Âge à partir de la date de naissance (format jj/mm/aaaa)
    naissance = _to_datetime(df.get(COL_NAISSANCE))
    df[COL_AGE] = ((today - naissance).dt.days / 365.25).round(1)

    # Ancienneté du mandat et de la fonction (en années)
    mandat = _to_datetime(df.get(COL_DEBUT_MANDAT))
    df["anciennete_mandat"] = ((today - mandat).dt.days / 365.25).round(1)
    fonction = _to_datetime(df.get(COL_DEBUT_FONCTION))
    df["anciennete_fonction"] = ((today - fonction).dt.days / 365.25).round(1)

    # Genre dérivé du code sexe (M/F)
    sexe = df.get(COL_SEXE, pd.Series(index=df.index, dtype="object")).astype(str)
    df["is_femme"] = sexe.str.upper().eq("F")
    df["is_homme"] = sexe.str.upper().eq("M")

    # Catégories socio-professionnelles (matching souple)
    csp = df.get(COL_CSP, pd.Series(index=df.index, dtype="object")).fillna("")
    df["is_cadre"] = csp.str.contains(CADRE_PATTERN, case=False, na=False, regex=True)
    df["is_retraite"] = csp.str.contains(RETRAITE_PATTERN, case=False, na=False, regex=True)

    # Région à partir du code département
    df[COL_REGION] = df[COL_DEPT_CODE].map(CODE_TO_REGION)

    return df


def _to_datetime(series) -> pd.Series:
    """Convertit une colonne de dates jj/mm/aaaa en datetime (NaT si absente)."""
    if series is None:
        return pd.Series(pd.NaT, index=range(0))
    return pd.to_datetime(series, format="%d/%m/%Y", errors="coerce")


@st.cache_data(ttl=86400, show_spinner=False)
def load_departements_geojson() -> dict:
    """Charge le GeoJSON des départements (cache 24 h)."""
    try:
        response = requests.get(GEOJSON_DEPARTEMENTS_URL, timeout=60)
        response.raise_for_status()
        return response.json()
    except Exception as exc:  # noqa: BLE001
        st.warning(f"Impossible de charger le fond de carte : {exc}")
        return {}


@st.cache_data(ttl=86400, show_spinner=False)
def geojson_dept_names() -> dict:
    """Renvoie {code: nom officiel} depuis le GeoJSON (libellés faisant foi)."""
    geojson = load_departements_geojson()
    return {
        f["properties"]["code"]: f["properties"].get("nom")
        for f in geojson.get("features", [])
        if f["properties"].get("code")
    }


@st.cache_data(ttl=86400, show_spinner=False)
def department_centroids() -> pd.DataFrame:
    """Calcule le centroïde (lon, lat) de chaque département depuis le GeoJSON."""
    geojson = load_departements_geojson()
    rows = []
    for feature in geojson.get("features", []):
        code = feature["properties"].get("code")
        points = list(_iter_coords(feature["geometry"]))
        if not code or not points:
            continue
        lon = sum(p[0] for p in points) / len(points)
        lat = sum(p[1] for p in points) / len(points)
        rows.append({COL_DEPT_CODE: code, "lon": lon, "lat": lat})
    return pd.DataFrame(rows)


def _iter_coords(geometry):
    """Itère récursivement sur toutes les paires [lon, lat] d'une géométrie."""
    coords = geometry.get("coordinates", [])

    def walk(node):
        if (
            isinstance(node, list)
            and len(node) == 2
            and all(isinstance(v, (int, float)) for v in node)
        ):
            yield node
        elif isinstance(node, list):
            for child in node:
                yield from walk(child)

    yield from walk(coords)


def aggregate_by_department(df: pd.DataFrame) -> pd.DataFrame:
    """Agrège les indicateurs par département."""
    empty_cols = [
        COL_DEPT_CODE, COL_DEPT_LABEL, "nb_elus", "nb_femmes", "pct_femmes",
        "age_moyen", "age_median", "pct_moins_40", "pct_plus_65",
        "pct_cadres", "pct_retraites",
    ]
    if df.empty or COL_DEPT_CODE not in df.columns:
        return pd.DataFrame(columns=empty_cols)

    # Agrégation par code (vérité géographique) : quelques lignes du RNE ont un
    # libellé erroné pour un même code ; on regroupe par code et on retient le
    # libellé majoritaire pour éviter des codes dupliqués sur la carte.
    grouped = (
        df.groupby(COL_DEPT_CODE, dropna=True)
        .agg(
            nb_elus=(COL_NOM, "count"),
            nb_femmes=("is_femme", "sum"),
            age_moyen=(COL_AGE, "mean"),
            age_median=(COL_AGE, "median"),
            pct_moins_40=(COL_AGE, lambda s: (s.dropna() < 40).mean() * 100),
            pct_plus_65=(COL_AGE, lambda s: (s.dropna() > 65).mean() * 100),
            pct_cadres=("is_cadre", "mean"),
            pct_retraites=("is_retraite", "mean"),
        )
        .reset_index()
    )

    # Libellé officiel depuis le GeoJSON (les libellés du RNE sont parfois
    # erronés) ; repli sur le libellé majoritaire du RNE si code hors GeoJSON.
    rne_labels = (
        df.groupby(COL_DEPT_CODE)[COL_DEPT_LABEL]
        .agg(lambda s: s.mode().iat[0] if not s.mode().empty else None)
    )
    noms = geojson_dept_names()
    grouped[COL_DEPT_LABEL] = grouped[COL_DEPT_CODE].map(
        lambda c: noms.get(c) or rne_labels.get(c)
    )

    grouped["pct_femmes"] = grouped["nb_femmes"] / grouped["nb_elus"] * 100
    grouped["pct_cadres"] = grouped["pct_cadres"] * 100
    grouped["pct_retraites"] = grouped["pct_retraites"] * 100
    return grouped.round(1)


def aggregate_by_region(df: pd.DataFrame) -> pd.DataFrame:
    """Agrège les indicateurs par région."""
    if df.empty or COL_REGION not in df.columns:
        return pd.DataFrame(columns=[COL_REGION, "nb_elus", "age_moyen", "pct_femmes"])

    sub = df[df[COL_REGION].notna()]
    grouped = (
        sub.groupby(COL_REGION)
        .agg(
            nb_elus=(COL_NOM, "count"),
            nb_femmes=("is_femme", "sum"),
            age_moyen=(COL_AGE, "mean"),
            age_median=(COL_AGE, "median"),
            pct_moins_40=(COL_AGE, lambda s: (s.dropna() < 40).mean() * 100),
            pct_plus_65=(COL_AGE, lambda s: (s.dropna() > 65).mean() * 100),
            pct_cadres=("is_cadre", "mean"),
            pct_retraites=("is_retraite", "mean"),
        )
        .reset_index()
    )
    grouped["pct_femmes"] = grouped["nb_femmes"] / grouped["nb_elus"] * 100
    grouped["pct_cadres"] = grouped["pct_cadres"] * 100
    grouped["pct_retraites"] = grouped["pct_retraites"] * 100
    return grouped.round(1)
