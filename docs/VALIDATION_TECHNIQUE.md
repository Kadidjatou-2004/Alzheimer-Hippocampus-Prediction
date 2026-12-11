# Validation technique V3

Environnement de calcul : Linux x86_64, Python 3.13.5, PyTorch 2.10.0+cpu, numpy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, XGBoost 3.1.3, matplotlib 3.10.8, pytest 9.0.2, joblib 1.5.3.

- Reconstruction `01_construire_base.py` : PASS ; comparaison complète `pandas.testing.assert_frame_equal` contre le CSV paires_ml original : PASS.
- Installation editable dans un nouvel environnement Linux réutilisant les bibliothèques déjà disponibles hors ligne : PASS. L'import `from alzheimer_gnn import variations_hippocampiques` depuis projet_data : PASS.
- `python -m pytest alzheimer_gnn/tests -q` : 14 passed. Contrôles de données, configuration, calculs, architecture, split par participant, normalisation et inférence avec les sept modèles sauvegardés.
- Exécution réelle du benchmark complet : 7 modèles, 60 époques max, validation croisée 5 plis, métriques et poids générés. Les métriques historiques des quatre méthodes initiales sont reproduites à l'arrondi affiché.
- Exécution réelle du benchmark rapide : 7 modèles, 10 époques, 0 pli, sortie séparée : PASS.
- Inférence sur le cas 1 avec les poids GNN complets : PASS ; inférence sur le cas 2 avec les poids GNN rapides : PASS ; test de cohérence pour chacun des sept modèles : PASS.
- Exécution des 5 notebooks numérotés et du prototype (noyau Python installé) : 6/6 PASS, sorties conservées dans les notebooks.
- Rapport HTML généré depuis les résultats réels, données et figures incorporées ; aucune ressource Internet. Les valeurs individuelles ne doivent pas être diffusées.

Limites : les installations depuis Internet, l'environnement Conda, les scripts .bat et les bibliothèques Windows n'ont pas été exécutés sur Windows. Les poids et joblib ont été relus sous Linux avec les versions spécifiées. Les résultats peuvent légèrement varier sur un autre matériel. Les données ADNI doivent rester privées. Pas d'optimisation systématique d'hyperparamètres, pas de validation externe ni de modèle exploitant les voxels 3D.
