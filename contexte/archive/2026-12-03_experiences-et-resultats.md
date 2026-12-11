2026-12-03 — Expériences et résultats vérifiés
==============================================

# 1. Vue d’ensemble

Le dépôt contient une expérience de régression tabulaire sur des mesures longitudinales FreeSurfer, et non une expérience d’apprentissage direct sur des IRM 3D brutes. La base utilisée est `data/cleaned/paires_ml.csv` : 1 867 paires, 578 participants, 16 régions d’entrée et deux cibles hippocampiques.

Les résultats enregistrés dans `results/metriques_test.csv` correspondent à un unique découpage train/validation/test par participant. Ils ne constituent pas une validation clinique ni une validation externe.

# 2. Construction du dataset ML

Fonction : `prepare()` dans `alzheimer_gnn/alzheimer_gnn/experiment.py`.

- Source : `data/raw/UCSFFSL_02_01_16_29Oct2026.csv` + correspondance `RID`/`PTID` de `ROSTER_29Oct2026.csv`.
- Paires : visites consécutives du même participant.
- Filtrage : `STATUS == complete`, `OVERALLQC == Pass`, `EXAMDATE` valide, `LONIUID` présent, `FLDSTRENG == 1.5`, mesures de 16 régions et volumes hippocampiques positifs et finis.
- Ambiguïtés : exclusion de toutes les lignes qui partagent un même `RID` et une même date (`duplicated(['RID','EXAMDATE'], keep=False)`).
- Résultat : 1 867 paires de 578 participants, 45 colonnes, aucune valeur manquante.

# 3. Définition du graphe et des entrées

16 nœuds, dans l’ordre défini par `REGIONS` : amygdale G/D, caudé G/D, pallidum G/D, putamen G/D, thalamus G/D, ventricule latéral G/D, ventricule inférieur G/D, accumbens G/D.

Pour chaque nœud, les caractéristiques numériques sont : volume à T0, volume à T1 et différence T1−T0. Un encodage one-hot de 16 dimensions identifie la région. Chaque nœud reçoit donc 19 caractéristiques. L’intervalle en jours est ajouté au niveau global.

La matrice d’adjacence est construite par `adjacency()` :

- auto-boucle sur chaque nœud ;
- liaison bilatérale entre les deux côtés d’une même structure ;
- liaisons entre structures consécutives du même hémisphère selon l’ordre de la liste `REGIONS` ;
- normalisation symétrique de type `D^(-1/2) A D^(-1/2)`.

Les arêtes sont heuristiques ; elles ne représentent pas une connectivité fonctionnelle ou anatomique mesurée et leur pertinence doit être justifiée/évaluée.

Les cibles sont `delta_gauche_mm3` et `delta_droit_mm3`. Les colonnes de volume hippocampique T0/T1 sont conservées pour calculer ces cibles, mais ne sont pas incluses dans `FEATURES`.

# 4. Découpage et prétraitement

Graine / reproductibilité :

- `train_test_split(..., random_state=42)` sur les RID ;
- `torch.manual_seed(42)` avant l’initialisation des modèles ;
- générateur du DataLoader initialisé avec `torch.Generator().manual_seed(42)` ;
- `torch.set_num_threads(2)`.
- Aucun `np.random.seed()` explicite n’est défini dans le code ; la séparation scikit-learn utilise néanmoins son `random_state` explicite.

Découpage par participant :

| Ensemble | Participants | Paires |
|---|---:|---:|
| Train | 404 | 1 297 |
| Validation | 87 | 281 |
| Test | 87 | 289 |
| Total | 578 | 1 867 |

Les groupes de RID sont disjoints. Les scalers des caractéristiques, de la durée et des cibles sont ajustés sur train seulement, puis appliqués à validation et test.

# 5. Modèles et hyperparamètres

| Expérience | Description / hyperparamètres | Artefacts |
|---|---|---|
| Médiane train | Prédit pour chaque sortie la médiane de la cible calculée sur train | Métriques dans `metriques_test.csv` ; pas de checkpoint |
| Ridge | `sklearn.linear_model.Ridge(alpha=10)` sur 48 valeurs régionales standardisées (16 × T0/T1/delta) aplaties + durée standardisée ; cibles standardisées sur train | Métriques dans `metriques_test.csv` ; modèle Ridge non sauvegardé |
| GNN | `RegionGNN`, 16 nœuds, 19 caractéristiques par nœud ; `Linear(19,32)` puis agrégation par A et ReLU ; `Linear(32,24)` après seconde agrégation ; flatten 16×24 + durée ; tête `Linear(385,64)`, ReLU, Dropout(0.15), `Linear(64,2)` | `results/GNN.pt`, `results/historique_GNN.csv` |
| Sans_aretes | Même architecture et mêmes paramètres, mais matrice d’adjacence identité ; ablation pour tester l’apport des arêtes | `results/Sans_aretes.pt`, `results/historique_Sans_aretes.csv` |

Hyperparamètres des réseaux :

- optimiseur Adam ;
- learning rate `0.001` ;
- weight decay `0.0001` ;
- batch size `64` ;
- fonction de perte `MSELoss` sur cibles standardisées ;
- maximum `60` époques ;
- early stopping : patience `12`, amélioration minimale de validation `1e-5` ;
- dropout `0.15` ;
- CPU, 2 threads dans le script.

Le GNN a 56 époques enregistrées et sa meilleure époque de validation est 44. Le réseau sans arêtes a 32 époques enregistrées et sa meilleure époque est 20.

# 6. Historique train/validation

Les fichiers `historique_GNN.csv` et `historique_Sans_aretes.csv` contiennent les colonnes `epoch`, `train_mse_standardisee`, `validation_mse_standardisee`.

| Modèle | Époques enregistrées | Meilleure époque | Train MSE standardisée à la meilleure époque | Validation MSE standardisée minimale |
|---|---:|---:|---:|---:|
| GNN | 56 | 44 | 0,702650 | 0,888034 |
| Sans arêtes | 32 | 20 | 0,696014 | 0,884445 |

Le réseau sans arêtes a une MSE de validation minimale légèrement meilleure que le GNN sur ce split. Les fichiers ne donnent pas MAE/RMSE/R² train et validation : ces métriques détaillées ne sont enregistrées que pour le test.

# 7. Résultats test exacts

Source : `results/metriques_test.csv`.

| Modèle | Côté | MAE (mm³) | RMSE (mm³) | R² |
|---|---|---:|---:|---:|
| Médiane train | Gauche | 84,730103 | 113,765572 | −0,004477 |
| Médiane train | Droit | 75,896194 | 105,230541 | −0,007524 |
| Ridge | Gauche | 78,683983 | 104,823144 | 0,147228 |
| Ridge | Droit | 71,498444 | 92,237254 | 0,225923 |
| GNN | Gauche | 76,364342 | 100,875073 | 0,210257 |
| GNN | Droit | 70,371574 | 92,444256 | 0,222444 |
| Sans_aretes | Gauche | 76,734619 | 101,400380 | 0,202010 |
| Sans_aretes | Droit | 71,303276 | 92,603706 | 0,219760 |

# 8. Quel est le meilleur modèle actuel ?

Il n’existe **pas de meilleur modèle unique sur toutes les métriques** :

- Si le critère prioritaire est la **MAE**, le GNN est le meilleur sur les deux côtés : 76,36 mm³ gauche et 70,37 mm³ droit.
- Pour le côté gauche, le GNN a aussi la meilleure RMSE (100,88) et le meilleur R² (0,2103) parmi les modèles comparés.
- Pour le côté droit, Ridge a une RMSE légèrement plus faible (92,24 contre 92,44) et un R² légèrement plus élevé (0,2259 contre 0,2224) que le GNN.
- L’avantage du GNN sur le réseau sans arêtes est faible : MAE améliorée d’environ 0,37 mm³ à gauche et 0,93 mm³ à droite.
- Le meilleur MSE de validation du réseau sans arêtes est légèrement meilleur que celui du GNN.

Conclusion honnête : **le GNN est le meilleur selon la MAE de test dans cette expérience et ce split, mais sa supériorité globale et l’apport des arêtes ne sont pas démontrés de façon robuste**. Ridge reste compétitif. Il faut répéter les expériences, faire une validation plus robuste et justifier le graphe avant de conclure.

# 9. Limites expérimentales

- Un seul split aléatoire par participant (seed 42), pas de validation croisée ni de répétition sur plusieurs seeds.
- Pas de validation externe ni clinique.
- Pas de seuil de performance défini par la professeure.
- Pas de MAE/RMSE train/validation sauvegardées ; seules les MSE standardisées d’apprentissage sont disponibles.
- Pas de recherche systématique d’hyperparamètres.
- Les arêtes sont heuristiques.
- Les données sont des mesures FreeSurfer longitudinales et non des voxels IRM.
- Les mesures FreeSurfer peuvent provenir d’un traitement longitudinal avec template intra-sujet multi-visites ; généralisation à deux IRM brutes isolées non démontrée.
- Les variations positives restent présentes ; elles peuvent refléter la variabilité de mesure, et ne sont pas supprimées arbitrairement.
- Aucun résultat de segmentation (Dice), classification ou diagnostic n’a été produit.

# 10. Tests logiciels

Les tests présents :

- `test_exemple_du_patient` ;
- `test_volume_invalide` ;
- `test_exclusion_cibles` ;
- `test_graphe` ;
- `test_sortie`.

Ils ont été exécutés lors de la création du présent dossier avec `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=alzheimer_gnn python -m pytest -p no:cacheprovider -q alzheimer_gnn/tests` : **5 passed in 2.07s**. Cela teste des fonctions et formes de tenseurs, pas la validité clinique du modèle.

# 11. Inspection visuelle des figures enregistrées

Les PNG des notebooks ont aussi été ouverts pendant l’audit :

- `06_apprentissage_gnn.png` : la MSE train continue de diminuer, tandis que la MSE validation atteint son minimum autour de l’époque 44 puis remonte/oscille. Cela est compatible avec un début de surapprentissage après le meilleur checkpoint ; l’early stopping conserve l’état de l’époque 44.
- `07_mae_test.png` : le GNN a les plus petites barres de MAE sur les deux côtés, mais l’écart avec `Sans_aretes` est très faible.
- `08_predictions_gnn.png` : les prédictions sont concentrées vers la moyenne et reproduisent mal plusieurs valeurs extrêmes ; le modèle tend à sous-estimer l’amplitude des grands changements.
- `05_cibles_ml.png` : la distribution des cibles est centrée autour de valeurs négatives, avec des queues et des valeurs positives ; cela confirme l’intérêt d’analyser les valeurs extrêmes plutôt que de les supprimer automatiquement.

Ces observations graphiques renforcent la conclusion : le premier GNN fonctionne techniquement, mais les résultats sont exploratoires et doivent être améliorés et validés.
