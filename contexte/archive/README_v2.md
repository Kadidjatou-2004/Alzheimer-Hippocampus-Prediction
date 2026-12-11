# Projet Alzheimer — IRM 3D, suivi longitudinal et GNN (ADNI)

**Projet universitaire / prototype de recherche :** comparer deux examens IRM T1/MP-RAGE du même participant et quantifier les variations anatomiques, notamment hippocampiques.

## Conformité à la structure exigée par la professeure
- `notebooks/` : analyses logiques numérotées, prototype clairement identifié, figures et archive.
- `alzheimer_gnn/alzheimer_gnn/` : package Python, configuration et fonctions réutilisables ; `setup.py` et `tests/`.
- `data/raw/` : fichiers ADNI originaux obtenus sous autorisation (ne pas publier).
- `data/processed/` : inventaire des IRM, diagnostics et mesures intermédiaires.
- `data/cleaned/` : visites de qualité stricte, cohortes et paires prêtes pour l'analyse.
- `scripts/` : traitements reproductibles, versionnés séparément des notebooks.
- `environment.yml` : dépendances Conda.

## Données disponibles (snapshot du 29 octobre 2026)
Les tableaux d'origine fournis comprennent ROSTER, DXSUM et UCSFFSL. Une archive personnelle contient deux acquisitions IRM DICOM de `002_S_0295` (166 DICOM chacune). L'ensemble **ne contient pas encore les IRM 3D des autres patients de la cohorte tabulaire**.

## Reproduire la base sur Windows / Linux / Mac
Ouvrir un terminal à la racine `projet_data/`, puis :

```bash
conda env create -f environment.yml
conda activate alzheimer-gnn
pip install -e ./alzheimer_gnn
python scripts/01_construire_base.py
jupyter lab
```

Ouvrir d'abord `notebooks/01-premiere-analyse-logique.ipynb`, puis `02-seconde-analyse-logique.ipynb`.

### IRM locales
Le petit ZIP de projet fournit un **inventaire** de deux séries, mais pas leurs pixels. Pour travailler avec les images 3D, placez votre archive `Alzheimer_Patient_002_S_0.zip` dans `data/raw/`. Lancez ensuite :

```bash
python scripts/02_inventorier_irm.py
python scripts/03_extraire_irm.py
```

Le ZIP « complet avec IRM » est fourni séparément : cette étape de copie n'y est pas nécessaire.

## Méthode : étapes déjà réalisées vs futures
**Réalisé :** exploration ROSTER/DXSUM/UCSFFSL, sélection QC stricte, 2 546 visites propres, formation des paires tabulaires, première cohorte pilote, inventaire des deux séries DICOM, base SQLite, figures descriptives.

**En attente :** examen réel des métadonnées DICOM (taille de voxel, orientation), contrôle visuel et recalage des images, acquisition des paires de la cohorte pilote, segmentation/représentation en graphes, modèle GNN, entraînement et test par patient. Aucune performance de modèle n'est revendiquée.

## Attention à la cible de régression
`delta_gauche_mm3` et `delta_droit_mm3` sont calculés **à partir des mesures FreeSurfer de référence**. Un GNN ne doit pas recevoir directement les deux volumes exacts comme entrées si sa sortie est la soustraction de ces deux volumes : il ne ferait qu'apprendre un calcul déjà déterministe.

Les variations de volume ne sont pas un pourcentage de progression globale d'Alzheimer. Ce projet est un prototype universitaire, pas un outil médical validé.

## Confidentialité et droits ADNI
Les données ADNI sont mises à disposition sous accord d'utilisation ; ce projet et les sorties participant-par-participant doivent être conservés dans un environnement privé d'enseignement/recherche autorisé. Ne pas publier le dépôt avec `data/raw/`, `data/processed/`, `data/cleaned/` ou `data/base_alzheimer_adni.sqlite` sur un dépôt public. La présentation externe doit privilégier les statistiques agrégées et respecter les exigences de citation/remerciement ADNI.

Source : https://adni.loni.usc.edu/data-samples/adni-data/

## Mise à jour : première expérience ML exécutée
Suivre `docs/DEMARRAGE_ML_WINDOWS.md`. Les nouveaux notebooks 03, 04 et 05 reconstruisent la base stricte, l'EDA et la comparaison GNN/Ridge/médiane/ablation sans arêtes. Les résultats pré-calculés se trouvent dans `results/` et `notebooks/figures/`. Les effectifs de cette expérience diffèrent légèrement de l'ancienne base SQLite (qui reste la base de démonstration initiale, non synchronisée avec `paires_ml.csv`). Le modèle traite les mesures FreeSurfer longitudinales, pas les voxels. Les arêtes sont heuristiques et ne représentent pas une connectivité anatomique mesurée. Ne pas diffuser les fichiers ADNI ni les identifiants en dehors de l'environnement autorisé.
