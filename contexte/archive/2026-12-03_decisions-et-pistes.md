2026-12-03 — Décisions, écarts et pistes de travail
==================================================

# 1. Décisions et justifications actuelles

| Décision | Justification | Statut |
|---|---|---|
| Utiliser ADNI comme source principale | Données longitudinales, identifiants participants, dates et mesures IRM/FreeSurfer | En cours |
| Conserver ROSTER, DXSUM, UCSFFSL et DATADIC en `data/raw/` | Sources brutes et dictionnaire permettant traçabilité et jointures | Fait |
| Relier ROSTER et UCSFFSL par `RID` | Le ROSTER associe `RID` à `PTID` ; jointure validée many-to-one dans le code | Fait |
| Conserver les diagnostics séparément | Les dates d’évaluation diagnostique ne sont pas nécessairement les dates IRM ; éviter les jointures hâtives | Fait |
| Utiliser les visites `complete` et `OVERALLQC == Pass` | Filtre QC de la cohorte FreeSurfer | Fait, mais ne remplace pas le QC DICOM |
| Pour ML v2, restreindre à 1,5 T et aux volumes positifs/finis | Réduire l’hétérogénéité et éliminer les mesures invalides | Fait pour l’expérience actuelle ; à reconsidérer scientifiquement |
| Exclure toutes les dates ambiguës `RID`/`EXAMDATE` en ML v2 | Éviter de choisir arbitrairement une série parmi plusieurs le même jour | Fait |
| Construire des paires consécutives | Respecter l’ordre temporel et éviter de comparer systématiquement une visite à un baseline incertain | Fait pour ML v2 |
| Cibles de travail : delta hippocampe gauche/droit | Cibles numériques cohérentes avec l’intérêt hippocampique du sujet | Proposition à confirmer avec la professeure |
| Exclure les volumes hippocampiques des entrées | Éviter que le modèle ne reçoive les mêmes valeurs dont la différence constitue la cible | Fait dans `FEATURES` |
| Séparer par RID | Empêcher les paires d’un même participant de se retrouver dans plusieurs splits | Fait |
| Standardiser uniquement à partir du train | Éviter la fuite d’information entre ensembles | Fait |
| Comparer GNN à médiane, Ridge et réseau sans arêtes | Déterminer si le modèle complexe apporte une valeur par rapport aux baselines | Fait pour un split |
| Traiter le GNN actuel comme prototype tabulaire | Les entrées proviennent des mesures FreeSurfer, pas des pixels IRM | À maintenir clairement dans toute présentation |

# 2. Pistes évoquées mais non encore tranchées

- **Segmentation et quantification** : prétraiter les deux IRM, segmenter les hippocampes, calculer les volumes et les différences. Cette chaîne pourrait être plus directe et interprétable que d’apprendre à prédire une soustraction déjà disponible dans les mesures de référence.
- **Régression supervisée sur les images** : fournir les deux IRM au modèle et estimer les changements anatomiques ; nécessite une cohorte de paires d’images avec références fiables.
- **CNN 3D ou réseau siamois** : architectures adaptées à des volumes 3D ou à la comparaison de deux examens, mais gourmandes en données et ressources.
- **GNN image-derived** : définir des nœuds anatomiques (régions/structures), des caractéristiques extraites des images et des arêtes justifiées ; les arêtes actuelles sont uniquement heuristiques.
- **Approche hybride** : segmentation/extraction de caractéristiques, puis graphe et régression GNN.
- **Taux annualisé** : possible calcul descriptif des variations par année, si scientifiquement pertinent ; ce n’est pas actuellement la cible du code.
- **Autres variables cibles** : autres régions cérébrales ou indicateurs, à décider selon les exigences de la professeure et les références disponibles.

# 3. Pistes écartées ou à ne pas refaire

- Ne pas prédire un « pourcentage global de progression d’Alzheimer » à partir d’une IRM : ce n’est pas l’objectif confirmé.
- Ne pas reformuler le projet comme une prédiction future à partir d’une seule IRM : la professeure a confirmé la comparaison de deux examens du même patient.
- Ne pas confondre variation volumétrique hippocampique et évolution clinique globale.
- Ne pas présenter le GNN tabulaire actuel comme un modèle entraîné sur les voxels 3D.
- Ne pas déclarer que 580 participants / 1 888 paires sont les effectifs du jeu ML v2 : ces nombres appartiennent au pipeline initial ; ML v2 est à 578 / 1 867.
- Ne pas coller `imageuid_freesurfer` dans le champ « Image ID » ADNI sans vérification : ce champ est distinct du `series_uid`/LONIUID et des IDs originaux.
- Ne pas télécharger toutes les données ADNI sans sélection. Le guide existant vise les séries T1/MP-RAGE de la sélection pilote.
- Ne pas télécharger REGISTRY/MRIQC par automatisme : le pipeline actuel ne les utilise pas.
- Ne pas considérer la simple différence entre deux volumes de référence comme une performance ML.
- Ne pas annoncer une validation médicale ou clinique.

# 4. Problèmes et corrections

## Effectifs différents entre deux versions

Cause : le pipeline initial filtre principalement les hippocampes et garde une ligne par date, alors que le pipeline ML impose aussi `LONIUID`, champ 1,5 T et 16 régions valides, puis supprime toutes les lignes des dates dupliquées. Les effectifs sont donc différents. Garder les deux bases distinctes et documentées.

## Rapport oral ancien

`docs/ETAT_AVANCEMENT_ET_ORAL.md` est daté du 27 novembre et indique qu’aucune régression n’a été entraînée. Cette phrase est périmée depuis l’ajout des notebooks 03–05 et des artefacts `results/`.

## SQLite pas à jour avec ML v2

La base SQLite contient la première préparation. `paires_ml.csv` est généré séparément et n’est pas importé dans SQLite. Ne pas prétendre que la base relationnelle contient l’expérience ML v2.

## Identifiants ADNI

Le fichier externe `ADNI_pilote_40_examens_identifiants.csv` garde séparés `series_uid`, `imageuid_freesurfer` et `image_id_original_*`. Les IDs originaux manquent pour les examens non locaux. La liste de 38 nombres donnée précédemment comme « Image ID » est en réalité fondée sur `imageuid_freesurfer` et doit être considérée comme une instruction erronée/non vérifiée. Rechercher par sujet, date et série puis vérifier le LONIUID dans IDA.

## Installation

`requirements-ml.txt` ne contient pas PyTorch, alors que `environment.yml` le contient et que le guide Windows donne une installation séparée. Ne pas supposer que l’installation de `requirements-ml.txt` seule suffit à entraîner le GNN.

# 5. Questions à confirmer avec la professeure

1. Les cibles `delta_gauche_mm3` et `delta_droit_mm3` sont-elles acceptables comme cible de régression principale ?
2. Faut-il une prédiction ML des deltas à partir des IRM, ou une segmentation suivie de quantification est-elle suffisante/attendue ?
3. Le GNN est-il une exigence, une proposition ou un choix libre ?
4. Quel niveau de cohorte et quelles métriques sont attendus ?
5. Le protocole d’évaluation doit-il être patient-indépendant avec validation croisée ou split fixe ?
6. Les mesures FreeSurfer ADNI peuvent-elles servir de vérité de référence, compte tenu de leur méthode longitudinale ?

# 6. Principes à respecter

- Séparer les faits vérifiés, les décisions de projet, les hypothèses et les questions ouvertes.
- Garder la traçabilité de chaque fichier transformé.
- Ne pas exposer les données ADNI hors de l’environnement autorisé.
- Documenter les versions, seeds, splits et métriques.
- Comparer toute architecture complexe à des baselines simples.
- Ne pas interpréter une performance sur un seul split comme une preuve générale.
