# Démonstration et interprétation — Axe 1

## Ordre conseillé (5 à 8 minutes)
1. Ouvrir le dossier dans VS Code. Montrer `README.md`, `environment.yml`, `notebooks`, le package imbriqué avec `setup.py`, `config.py`, `__init__.py`, `custom_funcs.py`, les tests, `data/raw`, `processed`, `cleaned` et `scripts/archive`. Le PDF TP2-3-5 définit cette organisation, pas le choix précis du modèle.
2. Expliquer les données et le nettoyage : 578 patients, 1 867 paires, aucune valeur manquante. Volumes FreeSurfer de deux visites, non images 3D. Les régions hippocampiques sont exclues des entrées car elles définissent la cible.
3. Expliquer les splits par patient : 404/87/87 (train/validation/test), 1 297/281/289 paires. La normalisation est ajustée sur le train. 5 plis de validation croisée sur les patients de développement ; validation interne pour l'arrêt anticipé. Le test historique a déjà été consulté en V2 : limite à signaler.
4. Montrer `results/DEMO.html`, la courbe d'apprentissage, les métriques et le graphe des erreurs. Montrer la comparaison au modèle sans arêtes, sans prétendre que le GNN est supérieur de manière robuste.
5. Lancer `python -m pytest alzheimer_gnn/tests -q` (14 tests dans la version livrée), puis `python scripts/04_demonstration.py --case 1 --model GNN` pour montrer une vraie inférence. Si souhaité, lancer le benchmark rapide (`--epochs 10 --folds 0 --out results/demo_rapide`) et expliquer que son protocole est différent du benchmark complet.
6. Conclure : acquisition des IRM brutes (1 891 séries reconnues sur ADNI, téléchargement en cours ; 554 références initiales non résolues), conversion, recalage, segmentation, puis expérience image-level. Ne pas annoncer que ces étapes sont déjà réalisées.

## Résultats réellement calculés
| Modèle | MAE G | MAE D | R² G | R² D |
|---|---:|---:|---:|---:|
| Médiane | 84,73 | 75,90 | -0,004 | -0,008 |
| Ridge | 78,68 | 71,50 | 0,147 | 0,226 |
| Random Forest | 79,31 | 72,07 | 0,146 | 0,171 |
| XGBoost | 79,14 | 71,07 | 0,167 | 0,209 |
| MLP | 76,93 | 70,59 | 0,203 | 0,228 |
| GNN | 76,36 | 70,37 | 0,210 | 0,222 |
| Sans arêtes | 76,73 | 71,30 | 0,202 | 0,220 |

La MAE (erreur absolue moyenne) et la RMSE sont en mm³ ; plus faible = mieux. R² est sans unité ; plus élevé = mieux. Le GNN améliore la MAE par rapport à la médiane mais l'avantage sur MLP et Sans_aretes est faible. Sur le test historique, MLP a même un R² droit légèrement supérieur au GNN. Les meilleurs epochs retenus par la validation : MLP 10, GNN 44, Sans_aretes 20.

## Validation croisée — 5 plis, MAE moyenne ± écart-type (mm³)
| Modèle | Gauche | Droit |
|---|---:|---:|
| Médiane | 82,36 ± 9,26 | 79,06 ± 4,19 |
| Ridge | 74,11 ± 8,14 | 71,96 ± 4,33 |
| Random Forest | 74,42 ± 8,85 | 72,85 ± 3,53 |
| XGBoost | 74,53 ± 7,94 | 72,17 ± 3,77 |
| MLP | 74,55 ± 7,76 | 71,29 ± 4,10 |
| GNN | 74,14 ± 7,56 | 71,93 ± 3,80 |
| Sans arêtes | 73,72 ± 7,69 | 71,51 ± 4,41 |

Le GNN n'est pas le meilleur en moyenne des plis. L'ablation montre que le bénéfice des arêtes n'est pas démontré ; aucun test statistique de supériorité n'a été réalisé. Le R² reste modeste (environ 0,21 à 0,22 pour le GNN historique). Les 5 plis quantifient une variabilité, pas un intervalle de confiance. Le benchmark emploie des hyperparamètres fixes, sans optimisation systématique. Les erreurs sont agrégées par paire (les patients ayant plus de visites pèsent davantage). Une validation externe et une comparaison sur images indépendantes restent nécessaires.

## Proposition de formulation orale
« Notre objectif final est de quantifier les changements anatomiques entre deux IRM 3D d'un patient. Comme le téléchargement des images est en cours, nous avons réalisé une première expérimentation rétrospective à partir des mesures anatomiques longitudinales FreeSurfer. Notre jeu contient 578 patients et 1 867 paires. Nous avons comparé sept modèles, en séparant les patients pour éviter les fuites entre ensembles. Le GNN obtient une MAE de 76,36 et 70,37 mm³ sur les deux hippocampes. Cependant, en validation croisée, le réseau sans arêtes et le MLP sont compétitifs. Nous ne pouvons donc pas encore conclure que les relations du graphe améliorent les performances. Cette étape valide la chaîne tabulaire de préparation, d'entraînement et d'évaluation, mais pas encore une régression sur des IRM brutes. »
