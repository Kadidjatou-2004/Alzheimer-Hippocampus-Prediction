2026-12-03 — Historique chronologique du projet et des échanges
==============================================================

Ce journal reconstitue les étapes visibles dans les documents, fichiers et échanges disponibles. Les dates de fichiers sont utilisées lorsque la date exacte d’un échange n’est pas certaine. Les informations non vérifiables sont signalées.

# 1. Définition initiale du sujet et clarification avec la professeure

Le projet a été présenté comme un travail universitaire intitulé « Étude de la progression de la maladie d’Alzheimer à partir d’IRM 3D ». La professeure a d’abord indiqué que le sujet relevait de la régression et que l’objectif général était de « faire le suivi de la progression de la maladie ». Le suivi devait pouvoir se faire après des intervalles variables, notamment un an ou deux ans.

L’utilisateur a ensuite demandé si le modèle devait prédire un pourcentage global de progression de la maladie, une valeur numérique telle qu’un score cognitif ou une variation de volume cérébral, et si la progression devait être estimée entre deux IRM ou dans le futur à partir d’une seule IRM.

Réponse officielle de la professeure enregistrée dans `CONTEXTE_PROJET_ALZHEIMER.docx` :

> « Le projet vise à développer un prototype d’assistant médical permettant de comparer une IRM cérébrale 3D acquise lors d’une visite de suivi à un examen antérieur du même patient. Le système devra identifier et quantifier les changements anatomiques observés, notamment au niveau des hippocampes, afin de fournir au médecin des éléments objectifs pour son évaluation. »

Cette clarification fixe le cadre : comparaison longitudinale de deux examens déjà réalisés du même patient, changements anatomiques observés, intérêt particulier pour les hippocampes. Elle ne fixe pas à elle seule la cible numérique exacte, les critères d’acceptation ni l’architecture finale.

Le document de contexte rappelle plusieurs distinctions à préserver :

- une diminution de volume hippocampique n’est pas un pourcentage global de progression de la maladie ;
- comparer T0 et T1 n’est pas prédire un examen futur à partir de T0 seulement ;
- calculer une différence entre deux mesures de référence ne constitue pas automatiquement un apprentissage supervisé ;
- un GNN nécessite une définition justifiée des nœuds, arêtes, caractéristiques et cibles ;
- les données d’un même patient ne doivent pas être réparties entre train et test ;
- le résultat est un prototype d’aide au médecin, pas un diagnostic autonome validé.

La cible proposée a été la variation absolue des volumes hippocampiques gauche/droit : `ΔV = V(T1) − V(T0)`, éventuellement accompagnée d’une variation relative. Cette cible reste une proposition technique à confirmer. Plusieurs architectures ont été évoquées : CNN 3D, réseau siamois, 3D U-Net, GNN et hybride. Le document précise que le GNN n’est pas automatiquement une obligation officielle.

# 2. Documents de projet et organisation académique

Un ZIP de rapport LaTeX `ProjetFedere_hela(1).zip` a été fourni. Il contient `main.tex`, `preambule.tex`, `page_garde.tex`, `references.bib`, `chapitres/01_comprehension_sujet.tex` et `chapitres/02_comprehension_donnees.tex`. Le rapport utilise la classe LaTeX `report`, un style de chapitre Glenn et des sections encadrées. Il s’agit d’un livrable connexe, distinct du dépôt Python `projet_data/`.

La professeure a également fourni le support `TP2-3-5.pdf` sur l’organisation standardisée d’un projet de Data Science. Il demande notamment :

- des notebooks numérotés, un prototype et des dossiers `archive/` et `figures/` ;
- un package Python avec `__init__.py`, `config.py`, `data.py`, `utils.py` et `setup.py` ;
- `data/raw/`, `data/processed/`, `data/cleaned/` et un `data/README.md` de traçabilité ;
- des scripts séparés des récits des notebooks, avec un dossier `archive/` ;
- un README de projet et `environment.yml`.

Le dépôt actuel reprend cette architecture sous le nom de package `alzheimer_gnn`.

# 3. Première collecte ADNI et demande de guidage pas à pas

L’utilisateur a partagé une capture d’écran du portail ADNI/LONI, dans l’interface « Analysis Ready Cohort (ARC) Builder », et a indiqué ne pas savoir quoi cliquer ni quelles données choisir. Il a demandé un accompagnement très détaillé, clic par clic.

Les archives ADNI fournies dans la conversation comprenaient :

- `ROSTER-download.zip` ;
- `Assessments-download.zip` ;
- `UCSF - Longitudinal FreeSurfer-download.zip` ;
- `UCSF - FreeSurfer Methods (PDF)-download.zip` ;
- `Alzheimer_Patient_002_S_0.zip`, une archive DICOM d’un participant ;
- des fichiers de référence comme `ADNI_002_S_0295_visites_T0_T1.csv`.

Les ZIP ROSTER, Assessments et UCSF contenaient aussi des copies du dictionnaire DATADIC. Le dépôt a retenu les fichiers CSV extraits et la documentation FreeSurfer.

# 4. Première préparation des données et base SQLite

Le premier pipeline a été organisé dans `scripts/01_construire_base.py` et `alzheimer_gnn/alzheimer_gnn/data.py`.

Étapes principales :

1. lecture de ROSTER, DXSUM et UCSFFSL ;
2. jointure ROSTER/UCSFFSL par `RID` pour ajouter le `PTID` ;
3. sélection des visites avec `OVERALLQC == 'Pass'`, `STATUS == 'complete'`, dates valides et volumes hippocampiques positifs ;
4. tri chronologique par participant ;
5. création de paires consécutives et de paires première-visite-vers-suivi ;
6. export des diagnostics séparément pour ne pas faire de jointure clinique/IRM naïve ;
7. création d’une cohorte de participants et d’une sélection pilote ;
8. création de la base SQLite et de figures descriptives.

Effectifs enregistrés : 3 570 lignes UCSFFSL / 761 participants ; 2 566 visites éligibles avant dédoublonnage ; 2 546 visites nettoyées ; 658 participants ; 580 participants ayant au moins deux visites ; 1 888 paires consécutives.

La base SQLite `data/base_alzheimer_adni.sqlite` a été créée pour la démonstration. Les tables et leurs effectifs sont listés dans `2026-12-03_donnees.md`.

# 5. Première acquisition DICOM et sélection pilote

L’archive `Alzheimer_Patient_002_S_0.zip` contient 332 DICOM, soit deux acquisitions MP-RAGE de 166 fichiers chacune, pour le même participant à deux dates. L’inventaire local contient deux séries. Le contrôle d’en-tête DICOM n’a pas encore été réalisé.

Une sélection technique de 20 participants a été créée dans `data/cleaned/selection_pilote_20_patients_IRM_a_telecharger.csv`. Elle demande des visites `sc` et `m12`, un champ magnétique identique de 1,5 T et un intervalle de 240 à 600 jours. Une seule paire de cette sélection est présente localement ; les 19 autres paires n’ont pas été téléchargées dans le dépôt.

L’utilisateur a demandé une présentation de l’état d’avancement. Un PowerPoint et des fichiers de démonstration ont été produits dans une version antérieure du projet. Le discours de présentation doit distinguer les données tabulaires des images DICOM réellement disponibles.

# 6. Première version du rapport d’avancement — document désormais partiellement obsolète

`docs/ETAT_AVANCEMENT_ET_ORAL.md` est daté du 27 novembre 2026. Il explique l’objectif, l’organisation du projet, les effectifs de la première cohorte et l’exemple de variations hippocampiques. Il affirme à cette date qu’aucune régression ni segmentation n’a encore été entraînée.

Cette affirmation est devenue obsolète après l’ajout de l’expérience ML v2, des résultats et du notebook `05-entrainement-gnn.ipynb`. Ne pas reprendre ce document comme état courant sans le mettre à jour.

# 7. Ajout de la base ML v2 et première expérience GNN

Une seconde chaîne, plus stricte, a été ajoutée dans `alzheimer_gnn/alzheimer_gnn/experiment.py`, avec les notebooks :

- `03-base-ml.ipynb` ;
- `04-analyse-exploratoire-ml.ipynb` ;
- `05-entrainement-gnn.ipynb`.

Elle filtre les visites `complete` et `Pass`, dates et LONIUID présents, champ 1,5 T, volumes strictement positifs et finis pour les 16 régions et les deux cibles, et écarte toutes les visites ambiguës ayant un doublon `RID`/date. Elle forme des paires consécutives.

La nouvelle cohorte ML compte 2 525 visites admissibles après exclusions, 578 participants et 1 867 paires. Cette cohorte n’est pas identique à la première cohorte de 580 participants / 1 888 paires.

Le GNN actuel représente chaque paire par un graphe de 16 régions sous-corticales. Chaque nœud reçoit les volumes T0/T1, leur différence et un encodage one-hot de la région ; l’intervalle temporel est une caractéristique globale. Les cibles sont les deltas hippocampiques gauche et droit, mais les volumes hippocampiques ne sont pas fournis comme caractéristiques d’entrée.

Le script compare une baseline médiane, Ridge, un GNN avec arêtes heuristiques et le même réseau sans arêtes. Les résultats sont enregistrés dans `results/metriques_test.csv`, les historiques dans `results/historique_*.csv`, les poids dans `results/GNN.pt` et `results/Sans_aretes.pt`, et les figures dans `notebooks/figures/`.

Cette expérience est tabulaire et rétrospective, basée sur les mesures FreeSurfer. Elle ne traite pas les voxels IRM. Les arêtes sont heuristiques et leur intérêt biologique n’est pas validé. Les performances sont modestes et l’avantage du GNN sur le réseau sans arêtes est faible.

# 8. Préparation de la récupération des images ADNI

Un fichier externe `ADNI_pilote_40_examens_identifiants.csv` a été créé pour les 40 visites (20 paires). Il contient `series_uid` (LONIUID), `imageuid_freesurfer` et des champs d’ID d’image originale. Pour les examens non locaux, les IDs originaux restent à confirmer.

Une réponse précédente a confondu les valeurs `imageuid_freesurfer` avec des Image ID à coller dans la recherche avancée. Le fichier CSV montre que ce n’est pas vérifié ; la procédure correcte consiste à rechercher le participant et à vérifier les dates/séries, en faisant correspondre le LONIUID / Series UID. Le guide `docs/ADNI_CLIC_PAR_CLIC.md` indique expressément de ne pas confondre LONIUID, IMAGEUID et numéro de fichier `Ixxxxx`.

L’utilisateur a demandé s’il fallait retourner sur ADNI, puis a demandé si l’assistant pouvait se connecter et télécharger les images. La réponse a été : pas d’accès à la session authentifiée de l’utilisateur, pas de téléchargement de données protégées à sa place ; l’assistant peut guider clic par clic à partir de captures d’écran, sans demander de mot de passe.

# 9. Préférences de travail de l’utilisateur

- Français simple et précis.
- Explications pédagogiques, progressives, détaillées et pratiques.
- Pour les logiciels et portails : étapes clic par clic, noms des menus et boutons, commandes exactes.
- L’utilisateur se décrit comme débutant et souhaite comprendre ce qu’il fait, pas seulement recevoir un gros script.
- Il souhaite accélérer le travail, mais il faut corriger les erreurs scientifiques et techniques plutôt que de masquer les limites.

# 10. État au 3 décembre 2026

Le dépôt Python est prêt à être repris et les artefacts ML tabulaires existent. Aucun nouveau téléchargement ADNI n’a été confirmé depuis la création de la sélection pilote. Le portail IDA n’a pas été ouvert dans une session contrôlée par l’assistant. La prochaine action concrète est de reprendre la recherche des séries T1/MP-RAGE à partir d’une capture de l’écran ADNI authentifié par l’utilisateur, puis de contrôler les identifiants et métadonnées avant tout téléchargement.
