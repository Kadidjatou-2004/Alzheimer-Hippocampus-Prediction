# Traçabilité des données (Axe 1, V3)

## Raw — tables fournies dans l'archive originale
- `ROSTER_29Oct2026.csv` : association RID/PTID, jointure many-to-one.
- `UCSFFSL_02_01_16_29Oct2026.csv` : 3 570 enregistrements, 761 participants, mesures longitudinales FreeSurfer. Source de toutes les variables et cibles utilisées.
- `DXSUM_29Oct2026.csv` : évaluations diagnostiques, conservées pour contexte, non utilisées dans ce benchmark.
- `DATADIC_29Oct2026.csv` : dictionnaire d'origine ; le PDF UCSF décrit la méthode et le QC.

## Processed — sorties intermédiaires
- `visites_eligibles_avant_dedoublonnage.csv` : script `01_construire_base.py` / `data.prepare()` ; jointure RID/PTID, dates valides, LONIUID présent, Pass/complete, 1,5 T, volumes strictement positifs et finis (2 565 visites).
- `Tables_03Dec2026.zip` : catalogue ARC de 4 595 images (métadonnées uniquement).
- `ADNI_correspondance_20261203.zip` : résultat de la correspondance des références avec les 1 891 Image IDs (axe 2). Non utilisé pour entraîner l'axe 1.
- `inventaire_irm_locales.csv` et `selection_pilote_20_patients_IRM_a_telecharger.csv` : inventaires historiques, non utilisés par le benchmark. Ils ne garantissent pas la présence locale des images.

## Cleaned — données finales de l'axe 1
- `visites_ml.csv` : 2 525 visites après exclusion de toutes les lignes dont le couple RID/date est ambigu ; 40 visites exclues (et non sélection arbitraire d'une série).
- `paires_ml.csv` : 1 867 paires consécutives, 578 participants. Produit par le même script 01. La reconstruction V3 a été comparée à la table V2 : égalité complète, aucune modification des paires ou valeurs.
- `regions_ml.csv` : correspondance des codes des 16 régions non hippocampiques.
- `../statistiques_ml.json` : effectifs à chaque étape.

Colonnes : identifiants et dates pour audit uniquement ; 32 volumes T0/T1, intervalle en jours, volumes hippocampiques de référence et leurs différences T1−T0. Le modèle ajoute 16 différences non hippocampiques. Les hippocampes, identifiants, dates et diagnostics ne sont jamais des features.

Notebooks 01/02/03 : sources, nettoyage et exploration. Le notebook 04 et le script 03 entraînent et évaluent les modèles, les résultats sont sauvegardés dans `results/`. Les CSV et ZIP de ce dossier doivent rester privés. Les anciens exports exploratoires et la base SQLite V1 ne sont pas nécessaires et ne sont pas distribués comme résultats actifs.
