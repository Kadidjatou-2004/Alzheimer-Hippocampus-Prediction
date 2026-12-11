# Alzheimer / ADNI — Axe 1, version 3

**Projet universitaire Data Science — estimation des changements hippocampiques à partir de deux visites (mesures FreeSurfer).**

## Démarrer immédiatement
1. Extraire tout le ZIP dans un dossier local privé, par exemple `C:\Alzheimer_Axe1_V3`.
2. Ouvrir `projet_data/results/DEMO.html` avec Chrome ou Edge : rapport autonome, sans Python ni Internet. Les valeurs affichées proviennent des calculs réellement effectués, mais le navigateur ne réentraîne pas le modèle.
3. Pour exécuter le code, suivre `docs/GUIDE_WINDOWS.md` (ou double-cliquer `INSTALLER_WINDOWS.bat`).
4. Pour préparer l'oral, lire `docs/ORAL_DEMONSTRATION.md`.

## Objectif et limites
Pour une paire consécutive d'un même participant, estimer les variations des hippocampes gauche/droit, `volume(T1) - volume(T0)` en mm³, à partir des volumes T0/T1 et des deltas de 16 autres régions, ainsi que du nombre de jours entre visites. Les volumes hippocampiques de référence, les identifiants, les diagnostics et les dates ne sont pas des entrées du modèle.

Il s'agit d'une **régression rétrospective**, pas d'une prédiction de l'avenir à T0, d'un diagnostic ou d'un entraînement sur les voxels des IRM. Les mesures FreeSurfer longitudinales peuvent exploiter plusieurs visites dans le gabarit intra-sujet. Le graphe est heuristique (liens symétriques, régions voisines dans l'ordre de la liste, boucles propres), pas une connectivité anatomique validée. La cible et l'architecture ML restent à confirmer avec l'enseignante ; le PDF fourni impose surtout l'organisation du projet.

## Structure demandée dans le TP
```
projet_data/
  notebooks/
    01-premiere-analyse-logique.ipynb
    02-seconde-analyse-logique.ipynb
    03-analyse-exploratoire.ipynb
    04-entrainement-et-evaluation.ipynb
    05-demonstration.ipynb
    prototype-experimental.ipynb
    archive/
    figures/
  alzheimer_gnn/
    alzheimer_gnn/
      __init__.py
      config.py
      data.py
      utils.py
      custom_funcs.py
      models.py
      experiment.py
      report.py
    tests/
    setup.py
    pyproject.toml
  data/
    raw/
    processed/
    cleaned/
    README.md
  scripts/
    01_construire_base.py
    02_analyser.py
    03_entrainer.py
    04_demonstration.py
    05_verifier_installation.py
    archive/
  results/
  docs/
  contexte/
  README.md
  environment.yml
  requirements-ml.txt
  requirements-notebooks.txt
  pytest.ini
```

Le `setup.py` installe le package imbriqué ; `__init__.py` expose `variations_hippocampiques`. Le `pytest.ini` donne priorité au dossier contenant le vrai package, sans mode importlib qui pouvait réintroduire le conflit. Le code source est réutilisé dans les notebooks et scripts. `config.py` centralise les chemins, régions, cibles et graine. Les dossiers supplémentaires `results`, `docs` et `contexte` servent à la reproductibilité et à la démonstration.

## Protocole et résultats
- 578 participants, 1 867 paires, aucune valeur manquante. 16 régions, 49 variables scalaires (48 mesures/deltas + intervalle). Encodage d'identité des régions pour le GNN.
- Split 404/87/87 participants, 1 297/281/289 paires, graine 42 ; aucune intersection de patients.
- Sept modèles : médiane, Ridge, Random Forest, XGBoost, MLP, GNN et GNN sans arêtes inter-régions. Hyperparamètres fixes, normalisation ajustée sur train, arrêt anticipé sur validation. Validation croisée GroupKFold 5 plis sur développement seulement, avec validation interne pour réseaux. Toutes les méthodes utilisent le même sous-ensemble train dans un pli.
- Métriques : MAE, RMSE, R² pour chaque côté. Les poids et figures de la version 3 sont inclus ; le test historique a déjà été consulté en V2, donc il ne constitue pas un nouveau test indépendant.
- Le GNN a la meilleure MAE sur le test historique (76,36 et 70,37 mm³). En validation croisée, Sans_aretes et MLP sont légèrement meilleurs selon le côté ; pas de preuve robuste d'un bénéfice des arêtes. Voir `docs/ORAL_DEMONSTRATION.md`.

## Conventions
- Les fichiers `raw` ne sont jamais modifiés par les scripts. Les sorties actives sont générées par le script 01 puis les scripts 02/03. L'expérience fournie est dans `results/`; les nouvelles exécutions écrivent dans un sous-dossier nouveau, sans écraser le benchmark livré.
- `data/README.md` décrit la provenance et la chaîne des données. `contexte/00_LISEZ-MOI_reprise.md` décrit la reprise et `contexte/archive/` conserve les notes V2 obsolètes.
- Python 3.13, CPU, dépendances déclarées dans `environment.yml` et les deux fichiers requirements. La commande d'installation de PyTorch CPU est séparée dans le guide. Les fichiers d'environnement pincent les dépendances directes ; les dépendances transitives peuvent varier.

## Confidentialité
Les données ADNI et les sorties au niveau des participants sont réservées aux utilisateurs autorisés. Ne pas publier le ZIP, les CSV, les modèles, les figures individuelles ou les identifiants. Les images 3D ne sont pas dans ce ZIP ; les téléchargements ADNI continuent séparément. Les résultats ne doivent pas être utilisés cliniquement. Le HTML local contient des valeurs dérivées de cas réels et reste privé même si les identifiants n'y sont pas affichés.
