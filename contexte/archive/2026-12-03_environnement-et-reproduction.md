2026-12-03 — Environnement, architecture du dépôt et reproduction
==================================================================

# 1. Racine du projet

Le projet inspecté est le contenu de `Projet_Alzheimer_ML_Entrainement.zip`, extrait dans `projet_data/`. L’archive contient 86 entrées. Les fichiers suivants ont été lus : README, data README, scripts Python, package Python, tests, notebooks, configuration, dépendances, métriques, historiques, checkpoints et base SQLite.

# 2. Arborescence importante

```text
projet_data/
├── README.md
├── AGENTS.md                         # ajouté le 03-12-2026
├── contexte/                         # dossier ajouté le 03-12-2026
│   ├── 00_LISEZ-MOI_reprise.md
│   ├── 2026-12-03_objectif-et-problematique.md
│   ├── 2026-12-03_donnees.md
│   ├── 2026-12-03_historique-conversation.md
│   ├── 2026-12-03_experiences-et-resultats.md
│   ├── 2026-12-03_decisions-et-pistes.md
│   ├── 2026-12-03_environnement-et-reproduction.md
│   └── 2026-12-03_prochaines-etapes.md
├── data/
│   ├── raw/                           # sources ADNI originales et documentation
│   ├── processed/                     # données intermédiaires et inventaire IRM
│   ├── cleaned/                       # cohortes et paires nettoyées
│   ├── base_alzheimer_adni.sqlite     # base relationnelle initiale
│   ├── statistiques_cohorte.json
│   └── statistiques_ml.json
├── notebooks/
│   ├── 01-premiere-analyse-logique.ipynb
│   ├── 02-seconde-analyse-logique.ipynb
│   ├── 03-base-ml.ipynb
│   ├── 04-analyse-exploratoire-ml.ipynb
│   ├── 05-entrainement-gnn.ipynb
│   ├── prototype-experimental.ipynb
│   ├── figures/
│   └── archive/
├── alzheimer_gnn/
│   ├── setup.py
│   ├── alzheimer_gnn/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── data.py
│   │   ├── utils.py
│   │   ├── custom_funcs.py
│   │   └── experiment.py
│   └── tests/
├── scripts/
│   ├── 01_construire_base.py
│   ├── 02_inventorier_irm.py
│   ├── 03_extraire_irm.py
│   ├── 04_experimenter_gnn.py
│   └── archive/
├── results/
│   ├── GNN.pt
│   ├── Sans_aretes.pt
│   ├── metriques_test.csv
│   ├── historique_GNN.csv
│   ├── historique_Sans_aretes.csv
│   ├── split_patients.csv
│   └── effectifs_split.json
├── docs/
│   ├── ADNI_CLIC_PAR_CLIC.md
│   ├── CONTROLES_QUALITE.md
│   ├── DEMARRAGE_ML_WINDOWS.md
│   ├── DEMONSTRATION_SQL.md
│   └── ETAT_AVANCEMENT_ET_ORAL.md  # document historique à mettre à jour
├── environment.yml
└── requirements-ml.txt
```

# 3. Rôle des fichiers essentiels

- `README.md` : objet du projet, structure, limites et état ML v2.
- `data/README.md` : provenance des sources et transformations.
- `alzheimer_gnn/alzheimer_gnn/config.py` : chemins `ROOT`, `RAW_DIR`, `PROCESSED_DIR`, `CLEAN_DIR`, `FIGURES_DIR`.
- `alzheimer_gnn/alzheimer_gnn/data.py` : chargement ROSTER/UCSFFSL/DXSUM, jointure participant, QC initial et paires.
- `alzheimer_gnn/alzheimer_gnn/utils.py` : calcul des variations hippocampiques absolues et relatives.
- `alzheimer_gnn/alzheimer_gnn/experiment.py` : préparation ML stricte, EDA, graphe, modèle, split, entraînement et métriques.
- `scripts/01_construire_base.py` : pipeline initial, CSV dérivés, SQLite et figures descriptives ; peut écraser les sorties correspondantes.
- `scripts/02_inventorier_irm.py` : inventorie les séries DICOM présentes dans une archive `*Patient*.zip` ; ne lit pas les en-têtes DICOM, marque le contrôle `non_realise`.
- `scripts/03_extraire_irm.py` : extrait `Alzheimer_Patient_002_S_0.zip` dans `data/raw/dicom_extraits/` avec protection contre la traversée de chemins ; ne convertit pas en NIfTI.
- `scripts/04_experimenter_gnn.py` : appelle `prepare()`, `explore()` et `train()`.
- `notebooks/01` et `02` : analyse logique et paires longitudinales initiales.
- `notebooks/03`, `04`, `05` : base ML, EDA et entraînement GNN.
- `notebooks/prototype-experimental.ipynb` : prototype de contrôle des données, explicitement non entraîné.
- `results/` : checkpoints, split, métriques test et historiques d’apprentissage.
- `docs/ADNI_CLIC_PAR_CLIC.md` : procédure de recherche des séries ADNI et mise en garde sur LONIUID/IMAGEUID.

Les notebooks sont présents sans sorties enregistrées (cellules sans `execution_count` et sans outputs dans les JSON). Les résultats calculés sont dans `results/` et les figures PNG.

# 4. Environnement déclaré

## `environment.yml`

- Python `3.13`
- NumPy `2.3.5`
- pandas `2.2.3`
- scikit-learn `1.8.0`
- Matplotlib `3.10.8`
- JupyterLab `4.5.3`
- ipykernel `7.2.0`
- pytest `9.0.2`
- pydicom `3.0.1`
- PyTorch `2.10.0`

## `requirements-ml.txt`

Contient NumPy, pandas, scikit-learn, Matplotlib, JupyterLab, ipykernel, pytest et pydicom aux versions indiquées ci-dessus, mais **ne contient pas PyTorch**. `environment.yml` inclut torch. Le guide Windows donne donc une commande distincte d’installation CPU.

## Environnement de calcul des résultats inclus

`docs/DEMARRAGE_ML_WINDOWS.md` indique que les résultats inclus ont été obtenus sous Linux, Python 3.13.5 et PyTorch 2.10.0 CPU. Le code appelle `torch.set_num_threads(2)`. Le modèle matériel exact, la RAM et la présence/absence d’un GPU physique ne sont pas documentés ; ne pas les inventer. Le PC Windows de l’utilisateur n’a pas été vérifié.

# 5. Commandes de reproduction sous Windows (cmd)

Depuis la racine `projet_data/` :

```bat
py -3.13 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements-ml.txt
python -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -e alzheimer_gnn
python -c "import torch, pandas, sklearn; print(torch.__version__)"
python -m pytest alzheimer_gnn/tests -q
python -m jupyterlab
```

Dans JupyterLab, sélectionner le kernel Python 3 (ipykernel), puis ouvrir et exécuter dans cet ordre :

1. `notebooks/03-base-ml.ipynb` ;
2. `notebooks/04-analyse-exploratoire-ml.ipynb` ;
3. `notebooks/05-entrainement-gnn.ipynb`.

Le notebook 01/02 correspond à la préparation initiale, pas à la nouvelle base ML stricte.

# 6. Commandes de reproduction sous Conda

Depuis `projet_data/` :

```bash
conda env create -f environment.yml
conda activate alzheimer-gnn
pip install -e ./alzheimer_gnn
python scripts/01_construire_base.py
jupyter lab
```

Pour reproduire l’expérience ML v2 par script, après installation des dépendances et depuis la racine :

```bash
python scripts/04_experimenter_gnn.py
```

Ce script reconstruit `data/cleaned/paires_ml.csv`, les statistiques ML, les figures d’EDA, les splits, les checkpoints, les historiques et les métriques. Il peut remplacer les fichiers de résultats existants ; faire une copie du dossier `results/` et des sorties avant de le relancer si l’on souhaite préserver les artefacts actuels.

# 7. Évaluation et consultation des résultats

Il n’existe pas de script d’évaluation indépendant. L’évaluation test est réalisée à la fin de `train()` et enregistrée dans `results/metriques_test.csv`.

Exemple de lecture :

```python
import pandas as pd
metriques = pd.read_csv('results/metriques_test.csv')
print(metriques)
```

Les historiques train/validation sont dans `results/historique_GNN.csv` et `results/historique_Sans_aretes.csv`. Le meilleur checkpoint GNN est `results/GNN.pt`. Le modèle Ridge n’est pas sauvegardé.

Pour les DICOM, le guide initial indique de déposer l’archive `Alzheimer_Patient_002_S_0.zip` dans `data/raw/`, puis :

```bash
python scripts/02_inventorier_irm.py
python scripts/03_extraire_irm.py
```

Ces scripts ne font ni QC complet des en-têtes, ni conversion NIfTI, ni recalage, ni segmentation. `pydicom` est dans les dépendances mais n’est pas appelé par les scripts actuels.

# 8. Tests vérifiés lors de la création du contexte

Commande exécutée sans écrire de bytecode ni de cache pytest :

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=alzheimer_gnn python -m pytest -p no:cacheprovider -q alzheimer_gnn/tests
```

Résultat : `5 passed in 2.07s`.

# 9. Fichiers et outils absents / à confirmer

- Aucun `AGENTS.md`, `CLAUDE.md`, `pyproject.toml`, `requirements.txt` générique ou fichier de lock n’était présent avant cette opération.
- Pas de script image-level complet, pas de conversion NIfTI, pas de pipeline de recalage ou segmentation.
- Pas de logs console complets ni de métriques train/validation en MAE/RMSE/R².
- Pas de GPU ou de spécification matérielle utilisateur documentés.
- Le fichier externe `ADNI_pilote_40_examens_identifiants.csv` et l’archive DICOM originale sont hors du ZIP ML courant.
