2026-12-03 — Prochaines étapes et point exact de reprise
=======================================================

# 1. Où en sommes-nous exactement ?

Le dépôt contient une base tabulaire ADNI propre et une première expérience ML reproductible. Les notebooks 03–05 et les artefacts de résultats existent ; les cinq tests logiciels passent. Le modèle GNN actuel est un prototype de régression sur mesures volumétriques FreeSurfer, et non un modèle qui prend deux volumes IRM 3D bruts en entrée.

Le pipeline d’imagerie reste inachevé : l’inventaire local ne contient que deux séries MP-RAGE d’un seul participant (332 fichiers DICOM au total), et les en-têtes n’ont pas encore été validés. La sélection pilote propose 20 paires sc/m12, mais 19 paires restent à récupérer et vérifier.

L’utilisateur est au point où il a demandé si l’assistant pouvait accéder à ADNI et télécharger les images. La réponse a été non pour l’accès à une session privée authentifiée ; l’assistant peut guider à partir de captures d’écran du portail ouvert par l’utilisateur. Aucun mot de passe ne doit être partagé.

# 2. Première action recommandée

**Reprendre le portail ADNI avec l’utilisateur, sans lancer un téléchargement à l’aveugle.**

1. L’utilisateur ouvre `https://ida.loni.usc.edu/` et se connecte avec son propre accès autorisé.
2. Il sélectionne l’étude ADNI.
3. Il ouvre Search & Download puis la recherche d’images avancée (le libellé peut varier selon la version IDA).
4. Il envoie une capture d’écran de la page, sans identifiants, mot de passe, adresse e-mail ou données de compte.
5. Le guidage reprend à partir de l’interface exacte affichée.

# 3. Recherche des examens de la cohorte pilote

Utiliser `data/cleaned/selection_pilote_20_patients_IRM_a_telecharger.csv` et, s’il est toujours disponible dans les fichiers de la conversation, `ADNI_pilote_40_examens_identifiants.csv`.

Pour chaque patient de la sélection :

- rechercher par `PTID`/Subject ID ;
- filtrer sur MRI et examiner les acquisitions anatomiques T1 3D, notamment MP-RAGE ;
- vérifier la date, le code de visite, le champ magnétique, la description de séquence et les métadonnées ;
- faire correspondre le `LONIUID` de la série / `series_uid` du CSV avec la série proposée dans IDA ;
- distinguer `LONIUID` (identifiant de série), `IMAGEUID`/`imageuid_freesurfer` et le numéro de fichier d’image `Ixxxxx` ;
- ne pas utiliser les 38 valeurs `imageuid_freesurfer` données par erreur précédemment comme des Image ID sans vérification.

Commencer par un ou deux patients pour vérifier la procédure, puis étendre au lot. La cible initiale est 19 paires supplémentaires (38 examens) si toutes les séries sont accessibles et conformes ; ce nombre est un objectif de pilote, pas une garantie d’accès ni une taille suffisante pour un GNN 3D robuste.

REGISTRY et MRIQC ne sont pas nécessaires à la reproduction du modèle ML actuel et ne sont pas utilisés par les scripts. Ne les télécharger que si une question de recherche précise le justifie.

# 4. Restaurer et contrôler les images déjà acquises

Le ZIP ML courant ne contient pas l’archive DICOM brute. Si l’utilisateur veut continuer localement avec la paire déjà téléchargée, copier l’archive originale `Alzheimer_Patient_002_S_0.zip` dans `data/raw/` (elle est présente dans les anciens fichiers fournis / ancien ZIP complet avec IRM), puis exécuter depuis la racine :

```bash
python scripts/02_inventorier_irm.py
python scripts/03_extraire_irm.py
```

Ces scripts inventorient les séries dans le ZIP puis extraient les fichiers. Ils ne font pas encore l’inspection DICOM détaillée. Étape suivante : lire les en-têtes avec pydicom, vérifier nombre de coupes, dimensions, orientation, PixelSpacing, SliceThickness/SpacingBetweenSlices, séquence, champ et correspondance de série. Ouvrir les séries dans 3D Slicer pour contrôle visuel. Conserver les métadonnées et les résultats QC.

# 5. Construire le pipeline image-level

Après récupération et validation des DICOM :

1. organiser les archives par participant, visite et série ;
2. convertir les séries DICOM vers NIfTI avec un outil approprié (par exemple dcm2niix) ;
3. contrôler orientation, dimensions, résolution, intensités et cohérence T0/T1 ;
4. définir les opérations de prétraitement et de recalage nécessaires ; éviter d’appliquer des transformations non justifiées ;
5. choisir une segmentation fiable des hippocampes et autres régions, ou vérifier les sorties FreeSurfer disponibles ;
6. obtenir les masques/mesures de référence et les contrôles qualité ;
7. décider de la représentation GNN : nœuds anatomiques, caractéristiques par nœud et arêtes justifiées ;
8. créer un vrai jeu de paires d’images T0/T1 avec une cible de référence clairement définie ;
9. séparer les patients avant tout ajustement des normalisations et entraînement ;
10. comparer à des baselines et évaluer sur des patients jamais vus.

Ne pas prétendre que la chaîne est achevée tant que conversion, QC, segmentation et extraction des caractéristiques image-level ne sont pas réalisées.

# 6. Améliorer l’expérience tabulaire actuelle

En parallèle, pour consolider le premier résultat :

- répéter les splits sur plusieurs seeds ou effectuer une validation croisée groupée par RID ;
- calculer MAE/RMSE/R² sur train, validation et test, pas seulement les MSE standardisées d’apprentissage ;
- analyser les résidus et les valeurs extrêmes ;
- comparer Ridge, autres baselines et GNN ;
- tester la stabilité et la pertinence des arêtes ;
- vérifier l’effet de l’intervalle temporel et envisager une cible annualisée seulement si justifiée ;
- documenter précisément le risque de traitement longitudinal FreeSurfer (template multi-visites) et la limite de généralisation à deux examens bruts indépendants.

Ne pas choisir le GNN uniquement parce que sa MAE test est légèrement meilleure sur un split. Dans l’expérience actuelle, le réseau sans arêtes a une MSE de validation légèrement meilleure, et Ridge obtient de meilleures métriques RMSE/R² sur l’hippocampe droit.

# 7. Mettre à jour les livrables après les validations

- mettre à jour `docs/ETAT_AVANCEMENT_ET_ORAL.md`, devenu obsolète sur l’état de l’entraînement ;
- mettre à jour `README.md` et `data/README.md` lorsque le pipeline image-level sera réellement ajouté ;
- garder les expériences et paramètres dans `results/` et le journal de contexte ;
- ajouter une interface de démonstration seulement après avoir stabilisé le pipeline ;
- rédiger le rapport en distinguant les étapes réalisées, les prototypes exploratoires et les étapes à venir.

# 8. Conditions de passage à une vraie validation du modèle image

Ne considérer l’expérience comme un modèle image-level entraîné que lorsque :

- les paires T0/T1 sont bien présentes et vérifiées ;
- les séries correspondent aux sujets, dates et identifiants attendus ;
- les images sont converties et QC ;
- les segmentations ou labels de référence sont disponibles et traçables ;
- les caractéristiques/graphes sont construits à partir des images ou de segmentations validées ;
- le split est indépendant par patient ;
- les métriques sont produites sur un jeu test distinct et analysées ;
- les limites et l’absence de validation clinique sont clairement indiquées.

# 9. Prochaine question à poser à l’utilisateur

« Ouvre ton compte ADNI/IDA, sélectionne ADNI, puis va dans Search & Download. Envoie-moi une capture de l’écran de recherche d’images avancée que tu vois actuellement (sans information de compte). »
