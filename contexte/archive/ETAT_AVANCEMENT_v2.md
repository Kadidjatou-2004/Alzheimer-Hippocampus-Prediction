# État d'avancement — préparation pour la présentation orale

**Date :** 27 novembre 2026 · **Sujet :** Étude de la progression de la maladie d’Alzheimer à partir d’IRM 3D et de GNN.

## Introduction (30 secondes)
Notre enseignante a confirmé que nous devons développer un prototype d'aide à la comparaison longitudinale de deux IRM 3D d'un même patient, en quantifiant notamment les changements hippocampiques. Il ne s'agit pas de prédire un pourcentage de progression globale de la maladie. Nous travaillons sur une formulation de régression, avec un GNN comme architecture envisagée/attendue dans le sujet.

## Organisation et collecte (45 secondes)
Nous avons adopté l'architecture standardisée du TP : notebooks numérotés, package Python, scripts, données raw/processed/cleaned, README et environnement reproductible. Nous avons téléchargé dans ADNI les tables ROSTER (7 457 lignes ; 5 168 participants), DXSUM (16 598 ; 3 798) et UCSFFSL (3 570 ; 761). Deux acquisitions IRM 3D T1/MP-RAGE d'un même patient, soit 332 DICOM, sont présentes localement.

## Première préparation des données (45 secondes)
Le premier contrôle qualité FreeSurfer conserve les visites complete + Pass, avec dates valides et volumes hippocampiques positifs. Après dédoublonnage par patient/date, la table contient 2 546 visites de 658 patients. Parmi eux, 580 ont au moins deux visites ; 1 888 paires temporelles consécutives sont calculables. Nous avons créé un jeu tabulaire CSV, une base SQLite et trois figures descriptives. Aucune régression ni segmentation n'a encore été entraînée.

## Démonstration réelle (30 secondes)
Chez le participant ADNI pseudonymisé 002_S_0295, la comparaison des mesures entre le 18/04/2006 et le 25/05/2007 donne : hippocampe gauche 3 162 → 3 125 mm³ (−37 mm³ ; −1,17 %) ; droit 3 283 → 3 257 mm³ (−26 mm³ ; −0,79 %). Ce sont des mesures anatomiques de référence, pas des résultats d'un GNN ni une progression clinique en pourcentage.

## Travaux futurs et risques (30 secondes)
Nous avons identifié une sélection pilote de 20 participants ayant deux visites sc/m12 et un champ magnétique cohérent. Une seule paire est déjà disponible localement ; les 19 autres sont à acquérir et contrôler. Ensuite : lecture des DICOM, contrôle qualité des séquences, recalage prudent, représentation des régions cérébrales en graphes, entraînement et validation par patients, comparaison à une méthode simple. La cible finale et les modalités de construction du GNN restent à confirmer avec la professeure.

## Démonstration hors ligne recommandée
- Montrer les dossiers `projet_data/` et le `README.md`.
- Ouvrir `data/base_alzheimer_adni.sqlite` dans DB Browser for SQLite (ou présenter `paires_reference_suivi.csv`).
- Afficher `notebooks/figures/01_effectifs_cohorte.png`.
- Montrer le patient `002_S_0295` et les deux lignes correspondantes ; expliquer T0 et T1.
- Montrer `selection_pilote_20_patients_IRM_a_telecharger.csv` ; insister sur l'absence des 19 paires DICOM.
- Ouvrir les deux acquisitions dans 3D Slicer uniquement si la vérification DICOM a été effectuée avant la présentation.

**Confidentialité :** les données ADNI participant-par-participant et les images sont soumises aux conditions d'accès ADNI. Usage privé conforme à l'autorisation, ne pas publier les fichiers bruts ou la base SQLite sur internet.
