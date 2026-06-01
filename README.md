# Exercice Streamlit — Répertoire National des Élus (RNE)

Application Streamlit qui affiche les élus français sur une carte de France,
à partir des données ouvertes du
[Répertoire National des Élus](https://www.data.gouv.fr/datasets/repertoire-national-des-elus-1).

## Démarrage

```bash
./do_start.sh --run
```

Le script crée l'environnement `.venv`, installe les dépendances et lance l'app.

## Structure

- `app.py` — point d'entrée
- `config/settings.py` — paramètres (sources, colonnes, carte)
- `data/loader.py` — chargement des données
- `visualization/` — carte et graphiques

## Ressources

- Données RNE : <https://www.data.gouv.fr/datasets/repertoire-national-des-elus-1>
- Streamlit : <https://streamlit.io/>
