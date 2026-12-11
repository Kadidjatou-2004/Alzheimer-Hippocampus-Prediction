# Reprise — version 3, 4 décembre 2026

Lire d'abord ce document, README.md, data/README.md et docs/ORAL_DEMONSTRATION.md. Les notes V2 se trouvent dans `archive/` et sont historiques : chemins et métrices peuvent être obsolètes. Le code et les résultats actifs priment.

- Axe 1 : base FreeSurfer reconstruite et identique à V2 (578 patients, 1867 paires). Package corrigé après ImportError Windows. Sept modèles entraînés et validation croisée par patient 5 plis. Poids, normalisations, métrices, prédictions et rapport HTML inclus. Les hyperparamètres sont fixes ; pas de tuning ni de preuve de supériorité GNN. Ce n'est pas un modèle image-level ni une prédiction à T0.
- Axe 2 : le catalogue ARC du 3 décembre, l'archive de correspondance et les 1891 Image IDs sont conservés dans data/processed. 1891 images reconnues par ADNI pour 570 patients, 1112 paires exactes identifiées chez 493 patients, 554 références encore à résoudre. Le portail annonçait 20,2 Go ; téléchargement par archives en cours. Pas de DICOM ou NIfTI dans cette distribution.
- Prochaine étape : exécuter les tests et l'inférence sur Windows pour la démonstration, puis relancer le benchmark complet si nécessaire ; reprendre la vérification des images et le pipeline 3D après réception. Ne pas inventer d'état de téléchargement, ni publier les données.
