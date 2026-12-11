2026-12-03 — Objectif et problématique du projet
================================================

# 1. Sujet

**Titre de travail :** Étude de la progression de la maladie d’Alzheimer à partir d’IRM 3D.

**Clarification officielle rapportée de la professeure :**

> « Le projet vise à développer un prototype d’assistant médical permettant de comparer une IRM cérébrale 3D acquise lors d’une visite de suivi à un examen antérieur du même patient. Le système devra identifier et quantifier les changements anatomiques observés, notamment au niveau des hippocampes, afin de fournir au médecin des éléments objectifs pour son évaluation. »

La professeure a également précisé que le sujet relève de la régression et que le suivi peut concerner des intervalles variables (par exemple un an ou deux ans). L’objectif confirmé est donc la **comparaison longitudinale de deux examens déjà réalisés**, pas la prédiction obligatoire d’un examen futur à partir d’une seule IRM.

# 2. Problématique de travail

Formulation de travail proposée dans le document `CONTEXTE_PROJET_ALZHEIMER.docx` :

« Comment développer un modèle de Machine Learning capable d'analyser deux IRM cérébrales 3D acquises à des moments différents chez un même patient, afin d'identifier et de quantifier les modifications anatomiques, notamment l'atrophie hippocampique, pour assister le médecin dans le suivi de la maladie d'Alzheimer ? »

Cette formulation synthétise l’objectif, mais elle ne doit pas être présentée comme une citation officielle de la professeure.

# 3. Type de tâche

- Tâche générale confirmée : régression / quantification de changements anatomiques.
- Formulation envisagée : régression multi-sorties (deux sorties numériques).
- Entrées souhaitées pour le système final : IRM 3D T0 et IRM 3D T1 du même patient, avec leurs métadonnées et l’intervalle temporel.
- Cibles de travail actuelles : variations de volume hippocampique gauche et droit, en mm³.
- Les deux IRM sont déjà acquises au moment de la comparaison ; T1 fait partie des entrées de la tâche de comparaison. Ce n’est pas une prédiction future à partir de T0 seulement.

# 4. Cible de régression proposée

La cible n’a pas été formellement imposée par la professeure. Le dépôt utilise les mesures UCSFFSL de FreeSurfer :

- `ST29SV` : volume hippocampique gauche (mm³) ;
- `ST88SV` : volume hippocampique droit (mm³).

Définition des cibles dans l’expérience ML :

```python
delta_gauche_mm3 = volume_gauche_t1_mm3 - volume_gauche_t0_mm3
delta_droit_mm3  = volume_droit_t1_mm3  - volume_droit_t0_mm3
```

Dans le code `alzheimer_gnn/experiment.py`, les colonnes cibles sont exactement :

```python
TARGETS = ['delta_gauche_mm3', 'delta_droit_mm3']
```

Une valeur négative indique une diminution de volume mesuré entre les deux visites ; une valeur positive indique une augmentation mesurée. Une variation de volume hippocampique n’est **pas** un pourcentage global de progression de la maladie d’Alzheimer et ne constitue pas à elle seule un diagnostic clinique.

Exemple observé dans le tableau de démonstration du participant déjà présent en DICOM : hippocampe gauche 3 162 → 3 125 mm³, soit −37 mm³ ; hippocampe droit 3 283 → 3 257 mm³, soit −26 mm³. Ces nombres sont des mesures FreeSurfer de référence, pas des prédictions du GNN.

# 5. Métriques de succès

Le dépôt utilise les métriques de régression suivantes :

- **MAE (mm³)** : erreur absolue moyenne, plus faible = meilleur ;
- **RMSE (mm³)** : racine de l’erreur quadratique moyenne, pénalise davantage les grandes erreurs ;
- **R²** : proportion de variance expliquée selon le jeu évalué, à interpréter avec prudence.

Aucun seuil minimal d’acceptation n’a été fourni par la professeure. Aucun seuil clinique ni niveau de performance clinique n’est défini. Pour une éventuelle segmentation, une métrique telle que Dice pourrait être pertinente, mais aucun masque de référence ni score Dice n’est présent dans le dépôt.

Le succès ne doit pas être défini uniquement par une amélioration minime de MAE. Il faut aussi une validation robuste, une comparaison à des baselines, une justification des graphes et une analyse des limites.

# 6. Architecture envisagée

Architectures évoquées dans le document de contexte : CNN 3D, réseau siamois à deux branches, segmentation 3D (par exemple 3D U-Net), GNN ou approche hybride. Le rapport LaTeX provisoire porte le thème GNN, et le dépôt contient un premier GNN tabulaire sur mesures FreeSurfer.

**À confirmer :** la professeure n’a pas explicitement imposé le GNN dans la réponse reproduite. Le choix final doit être justifié par la nature des données, la cible, la taille de la cohorte et les ressources disponibles.

# 7. Contraintes et préférences

- Forte contrainte de temps exprimée par l’utilisateur ; souhait d’avancer rapidement, mais sans présenter comme final un prototype non validé.
- L’utilisateur se considère débutant sur les portails et outils de ce projet ; il demande des explications en français, très détaillées, progressives, clic par clic, avec les noms exacts des boutons et commandes.
- L’environnement de travail prévu côté utilisateur est Windows ; la configuration matérielle exacte de son PC (CPU, RAM, GPU/VRAM) n’est pas documentée et reste **à confirmer**.
- Les expériences enregistrées ont été produites sous Linux, Python 3.13.5 et PyTorch 2.10.0 CPU ; elles ne prouvent pas que l’installation Windows a déjà été reproduite sur le PC de l’utilisateur.
- Données ADNI sous conditions d’accès : conserver les données au niveau participant dans un environnement privé autorisé.

# 8. Questions scientifiques encore ouvertes

1. Confirmer avec la professeure si les deux deltas hippocampiques sont les cibles attendues ou si d’autres indicateurs anatomiques doivent être quantifiés.
2. Confirmer si le modèle attendu doit être un GNN et quelle représentation de graphe est acceptable.
3. Décider si le système final doit produire les mesures par segmentation/quantification, par régression supervisée, ou par approche hybride.
4. Définir précisément le protocole de référence et les critères d’évaluation.
5. Vérifier si les sorties FreeSurfer existantes sont adaptées à la tâche image-pair et si le traitement longitudinal (template intra-sujet) introduit des limites pour l’usage visé.
6. Fixer la taille de cohorte image nécessaire et les ressources de calcul disponibles.
