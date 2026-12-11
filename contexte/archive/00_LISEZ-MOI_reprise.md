2026-12-03 — Point d’entrée et reprise du projet Alzheimer / ADNI
================================================================

# 1. Résumé du projet

Projet universitaire de Data Science / Machine Learning intitulé **« Étude de la progression de la maladie d’Alzheimer à partir d’IRM 3D »**. La professeure a confirmé que le prototype doit comparer une IRM cérébrale 3D acquise lors d’une visite de suivi avec un examen antérieur du même patient, puis identifier et quantifier des changements anatomiques, notamment au niveau des hippocampes. La professeure a indiqué qu’il s’agit d’un problème de régression, mais **la cible numérique exacte et l’architecture finale ne sont pas formellement imposées dans les éléments disponibles**.

Le dépôt contient maintenant deux niveaux de travail qu’il faut impérativement distinguer :

1. **Base tabulaire FreeSurfer et première expérience ML** : 1 867 paires de visites consécutives de 578 participants, avec mesures de 16 régions cérébrales en entrée et deux variations hippocampiques comme cibles. Un GNN, un réseau sans arêtes, une régression Ridge et une baseline médiane ont été comparés. C’est une expérience rétrospective sur des mesures dérivées de FreeSurfer, pas un GNN entraîné sur les voxels des IRM.
2. **Pipeline d’imagerie 3D** : deux séries IRM T1/MP-RAGE d’un seul participant sont présentes dans l’archive DICOM d’origine (166 fichiers DICOM par série, 332 au total). Les en-têtes DICOM, les pixels, le recalage et les segmentations n’ont pas encore été contrôlés dans le dépôt. Les 19 autres paires de la sélection pilote restent à acquérir et vérifier.

# 2. État actuel vérifié dans le dépôt

- Projet extrait dans `projet_data/` à partir de `Projet_Alzheimer_ML_Entrainement.zip`.
- Les tableaux bruts ADNI ROSTER, DXSUM, UCSFFSL et le dictionnaire DATADIC sont présents dans `data/raw/`.
- La base de préparation initiale compte 2 546 visites QC retenues, 658 participants et 1 888 paires longitudinales.
- La base ML plus stricte `data/cleaned/paires_ml.csv` compte 1 867 paires et 578 participants, sans valeur manquante.
- Le split enregistré est fait par participant (RID) : 404 train / 87 validation / 87 test, soit 1 297 / 281 / 289 paires.
- Les artefacts `results/GNN.pt` et `results/Sans_aretes.pt`, les historiques d’apprentissage et `results/metriques_test.csv` sont présents.
- Les cinq tests définis dans `alzheimer_gnn/tests/` ont été relancés lors de la préparation de ce dossier et passent : `5 passed`.
- Le dernier ZIP ML ne contient pas l’archive DICOM brute. Celle-ci existe séparément sous le nom `Alzheimer_Patient_002_S_0.zip` dans les fichiers fournis précédemment et dans l’ancien ZIP « complet avec IRM ».
- Aucun `AGENTS.md` n’existait à la racine ; un nouveau fichier est ajouté conformément à la demande.

# 3. Lecture recommandée

Lire dans cet ordre :

1. `00_LISEZ-MOI_reprise.md` — résumé, écarts connus et prompt de reprise.
2. `2026-12-03_objectif-et-problematique.md` — objectif confirmé, tâche et cible proposée.
3. `2026-12-03_donnees.md` — sources ADNI, tailles, variables, nettoyage et limites.
4. `2026-12-03_historique-conversation.md` — chronologie des décisions et échanges.
5. `2026-12-03_experiences-et-resultats.md` — expériences, hyperparamètres et métriques exactes.
6. `2026-12-03_decisions-et-pistes.md` — décisions, points ouverts et erreurs à ne pas répéter.
7. `2026-12-03_environnement-et-reproduction.md` — architecture, versions et commandes.
8. `2026-12-03_prochaines-etapes.md` — état précis de la reprise et prochaine action.

Ensuite, vérifier les fichiers du dépôt eux-mêmes. Le code et les données présents dans `projet_data/` priment sur les souvenirs de conversation et sur les anciens documents d’avancement.

# 4. Écarts et précautions importants

1. **Deux tailles de cohorte différentes** : 580 participants / 1 888 paires correspondent à la première préparation (`paires_consecutives.csv`). La base ML stricte est distincte : 578 participants / 1 867 paires (`paires_ml.csv`). Ne pas mélanger ces effectifs.
2. **Rapport d’avancement obsolète** : `docs/ETAT_AVANCEMENT_ET_ORAL.md`, daté du 27 novembre 2026, dit qu’aucune régression ni segmentation n’a été entraînée. Cette phrase est dépassée par les résultats de l’expérience ajoutée ensuite dans `results/` et le notebook 05.
3. **Pas de GNN 3D image à ce stade** : le GNN actuel consomme des mesures volumétriques FreeSurfer. Il ne consomme pas les voxels DICOM/NIfTI.
4. **Cible proposée, non confirmée comme cible officielle** : les deltas des volumes hippocampiques gauche/droit sont une formulation de travail. La professeure a confirmé la quantification des changements anatomiques, particulièrement hippocampiques, mais pas explicitement ces deux colonnes comme seules cibles.
5. **Architecture GNN non confirmée comme obligation par la réponse de la professeure** : le titre du rapport provisoire mentionne les GNN, mais le document de contexte indique que plusieurs architectures restent envisageables.
6. **Identifiants d’images ADNI** : le fichier externe `ADNI_pilote_40_examens_identifiants.csv` distingue `series_uid`, `imageuid_freesurfer` et `image_id_original_*`. Les valeurs `imageuid_freesurfer` ne doivent pas être utilisées automatiquement comme « Image ID » dans le portail ADNI. Pour retrouver la série, faire correspondre le `LONIUID` / `series_uid` et vérifier la notice de l’image dans IDA. Une réponse précédente a proposé à tort de coller les `imageuid_freesurfer` dans le champ Image ID : ne pas reproduire cette instruction.
7. **SQLite et ML v2** : `data/base_alzheimer_adni.sqlite` contient les tables de la préparation initiale ; il n’a pas été mis à jour avec `paires_ml.csv`.
8. **Dépendances** : `requirements-ml.txt` ne liste pas PyTorch, alors que `environment.yml` et `docs/DEMARRAGE_ML_WINDOWS.md` le prévoient. Sur Windows, la commande d’installation CPU de PyTorch est séparée.
9. **Données ADNI** : ne pas publier les fichiers bruts, les données au niveau participant, les identifiants ni la base SQLite. Respecter les conditions d’accès ADNI.

# 5. Dernier point de la conversation

L’utilisateur a demandé si l’assistant pouvait se connecter à ADNI et télécharger les données. La réponse a précisé que l’assistant ne peut pas accéder à une session IDA authentifiée ni télécharger des données protégées à la place de l’utilisateur. La prochaine étape côté portail est d’ouvrir la session ADNI autorisée et d’envoyer une capture de l’écran affiché, sans jamais communiquer le mot de passe. Le guidage doit être fait clic par clic.

# 6. Prompt de reprise à copier-coller

> Je reprends un projet de machine learning commencé avec une autre IA. Lis d'abord `contexte/00_LISEZ-MOI_reprise.md`, puis les autres fichiers du dossier `contexte/` dans l'ordre chronologique, puis parcours le dépôt pour vérifier que les fichiers de contexte correspondent à l'état réel du code. Ensuite, résume-moi en quelques phrases où nous en sommes, indique quel est le meilleur modèle actuel avec ses métriques, et propose-moi la prochaine étape.
