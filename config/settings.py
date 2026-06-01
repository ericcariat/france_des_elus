"""
Configuration globale : sources de données du RNE, noms de colonnes,
correspondance département → région, indicateurs et paramètres de carte.
"""

# Métadonnées de l'application
APP_TITLE = "La France des élus comme vous ne l'avez jamais vue"
APP_DESCRIPTION = (
    "**Où trouve-t-on…**\n\n"
    "- le plus de femmes élues ?\n"
    "- les maires les plus jeunes ?\n"
    "- le plus de cadres ou de retraités ?\n\n"
    "Choisissez un indicateur, puis explorez la carte, les classements et la vue 3D."
)

# Sources de données du RNE (CSV, séparateur « ; », encodage UTF-8)
ELUS_CONFIG = {
    "maires": {
        "label": "Maires",
        "url": "https://static.data.gouv.fr/resources/repertoire-national-des-elus-1/20250312-164715/elus-maires-mai.csv",
        "description": "Maires des communes françaises (~35 000 élus).",
    },
    "conseillers_departementaux": {
        "label": "Conseillers départementaux",
        "url": "https://static.data.gouv.fr/resources/repertoire-national-des-elus-1/20250312-164544/elus-conseillers-departementaux-cd.csv",
        "description": "Élus des conseils départementaux (~4 000 élus).",
    },
    "conseillers_municipaux": {
        "label": "Conseillers municipaux",
        "url": "https://static.data.gouv.fr/resources/repertoire-national-des-elus-1/20250312-164444/elus-conseillers-municipaux-cm.csv",
        "description": "Élus des conseils municipaux (~490 000 élus — chargement plus long).",
    },
}

DEFAULT_ELU_TYPE = "maires"

# Noms de colonnes (tels que livrés par data.gouv)
COL_DEPT_CODE = "Code du département"
COL_DEPT_LABEL = "Libellé du département"
COL_COMMUNE = "Libellé de la commune"
COL_NOM = "Nom de l'élu"
COL_PRENOM = "Prénom de l'élu"
COL_SEXE = "Code sexe"
COL_NAISSANCE = "Date de naissance"
COL_CSP = "Libellé de la catégorie socio-professionnelle"
COL_DEBUT_MANDAT = "Date de début du mandat"
COL_DEBUT_FONCTION = "Date de début de la fonction"

# Colonnes calculées par le loader
COL_AGE = "Âge"
COL_REGION = "Région"

# Patterns de matching souple des catégories socio-professionnelles.
# « ancien » couvre les retraités codés « Ancien cadre / employé / ouvrier… »
# (les libellés « Retraité… » sont marqués obsolètes dans le RNE).
CADRE_PATTERN = r"cadre"
RETRAITE_PATTERN = r"retrait|ancien"

# Effectif minimum d'élus par département pour figurer dans les classements
MIN_ELUS_CLASSEMENT = 5

# Indicateurs agrégés : libellé -> métadonnées (colonne, échelle, unité, format)
INDICATORS = {
    "% femmes": {"col": "pct_femmes", "scale": "RdPu", "unit": "%", "decimals": 1},
    "Âge moyen": {"col": "age_moyen", "scale": "Viridis", "unit": "ans", "decimals": 1},
    "Âge médian": {"col": "age_median", "scale": "Viridis", "unit": "ans", "decimals": 1},
    "% moins de 40 ans": {"col": "pct_moins_40", "scale": "Greens", "unit": "%", "decimals": 1},
    "% plus de 65 ans": {"col": "pct_plus_65", "scale": "Oranges", "unit": "%", "decimals": 1},
    "% cadres": {"col": "pct_cadres", "scale": "Blues", "unit": "%", "decimals": 1},
    "% retraités": {"col": "pct_retraites", "scale": "Purples", "unit": "%", "decimals": 1},
}

# Cartes KPI « Département le plus… » : (titre, colonne, sens, label valeur, unité)
KPI_CARDS = [
    ("Le plus féminin", "pct_femmes", "max", "femmes", "%"),
    ("Le plus jeune", "age_moyen", "min", "âge moyen", "ans"),
    ("Le plus âgé", "age_moyen", "max", "âge moyen", "ans"),
    ("Le plus cadre", "pct_cadres", "max", "cadres", "%"),
    ("Le plus retraité", "pct_retraites", "max", "retraités", "%"),
]

# Fond de carte : GeoJSON des départements, propriété « code » = code RNE
GEOJSON_DEPARTEMENTS_URL = (
    "https://raw.githubusercontent.com/gregoiredavid/france-geojson/"
    "master/departements-version-simplifiee.geojson"
)
GEOJSON_FEATURE_KEY = "properties.code"

MAP_CENTER = {"lat": 46.6, "lon": 2.2}
MAP_ZOOM = 4.4

# Correspondance code département -> région (métropole + DROM)
CODE_TO_REGION = {
    # Auvergne-Rhône-Alpes
    **{c: "Auvergne-Rhône-Alpes" for c in
       ["01", "03", "07", "15", "26", "38", "42", "43", "63", "69", "73", "74"]},
    # Bourgogne-Franche-Comté
    **{c: "Bourgogne-Franche-Comté" for c in
       ["21", "25", "39", "58", "70", "71", "89", "90"]},
    # Bretagne
    **{c: "Bretagne" for c in ["22", "29", "35", "56"]},
    # Centre-Val de Loire
    **{c: "Centre-Val de Loire" for c in ["18", "28", "36", "37", "41", "45"]},
    # Corse
    **{c: "Corse" for c in ["2A", "2B"]},
    # Grand Est
    **{c: "Grand Est" for c in
       ["08", "10", "51", "52", "54", "55", "57", "67", "68", "88"]},
    # Hauts-de-France
    **{c: "Hauts-de-France" for c in ["02", "59", "60", "62", "80"]},
    # Île-de-France
    **{c: "Île-de-France" for c in ["75", "77", "78", "91", "92", "93", "94", "95"]},
    # Normandie
    **{c: "Normandie" for c in ["14", "27", "50", "61", "76"]},
    # Nouvelle-Aquitaine
    **{c: "Nouvelle-Aquitaine" for c in
       ["16", "17", "19", "23", "24", "33", "40", "47", "64", "79", "86", "87"]},
    # Occitanie
    **{c: "Occitanie" for c in
       ["09", "11", "12", "30", "31", "32", "34", "46", "48", "65", "66", "81", "82"]},
    # Pays de la Loire
    **{c: "Pays de la Loire" for c in ["44", "49", "53", "72", "85"]},
    # Provence-Alpes-Côte d'Azur
    **{c: "Provence-Alpes-Côte d'Azur" for c in
       ["04", "05", "06", "13", "83", "84"]},
    # Départements et régions d'outre-mer
    "971": "Guadeloupe",
    "972": "Martinique",
    "973": "Guyane",
    "974": "La Réunion",
    "976": "Mayotte",
}
