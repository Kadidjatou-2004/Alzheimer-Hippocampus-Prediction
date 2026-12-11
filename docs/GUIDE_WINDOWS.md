# Guide Windows — exécution pas à pas

## 0. Démonstration sans installation (à tester en premier)
Extraire complètement le ZIP (ne pas ouvrir un fichier à l'intérieur du ZIP). Dans `projet_data`, double-cliquer sur `DEMONSTRATION_WINDOWS.bat` ou ouvrir directement `results/DEMO.html` dans Edge/Chrome. Le rapport est autonome et présente les résultats réels de l'entraînement déjà exécuté. Le sélecteur affiche les prédictions sauvegardées ; le script 04 fera ensuite une inférence véritable.

## 1. Ouvrir le bon dossier
Dans l'Explorateur Windows, ouvrir le dossier `projet_data` qui contient `README.md`, `environment.yml` et `scripts`. Cliquer dans la barre d'adresse, écrire `cmd`, puis Entrée. Ne pas utiliser les commandes suivantes dans PowerShell sans adaptation. Ne pas coller toutes les lignes d'un coup : exécuter **une commande, Entrée, attendre son résultat**, puis la suivante. Dans VS Code, ouvrir le dossier `projet_data` et choisir le terminal Command Prompt.

```bat
dir
py -3.13 --version
```
Si `py` est introuvable mais que Python 3.13 est installé dans `C:\Python313`, essayer `C:\Python313\python.exe --version`.

## 2. Installation (méthode automatique OU manuelle)
**Option automatique :** double-cliquer `INSTALLER_WINDOWS.bat` depuis le dossier extrait. Elle installe le minimum nécessaire au benchmark, le package local, vérifie l'import et exécute les tests. La première installation nécessite Internet et le téléchargement de PyTorch CPU/XGBoost peut être volumineux. Il est possible de suspendre temporairement les téléchargements ADNI si le débit est trop faible. Ne pas réutiliser l'ancien environnement supprimé.

**Option manuelle :**
```bat
py -3.13 -m venv .venv
```
Si le lanceur `py` n'existe pas : `C:\Python313\python.exe -m venv .venv` (seulement si ce chemin existe).

```bat
.venv\Scripts\activate.bat
python --version
python -m pip install --upgrade pip setuptools==82.0.1 wheel
python -m pip install -r requirements-ml.txt
python -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -e ./alzheimer_gnn --config-settings editable_mode=compat --no-build-isolation --no-deps
```
L'invite doit indiquer `(.venv)` et Python 3.13.x. Ne pas installer CUDA. Les versions directes ont été vérifiées dans l'environnement de calcul Linux. Le téléchargement pip et les exécutables Windows ne peuvent pas être testés sur ton PC depuis cet environnement.

## 3. Vérifier la correction de l'erreur d'import
```bat
python -c "import alzheimer_gnn; from alzheimer_gnn import variations_hippocampiques; print(alzheimer_gnn.__file__, variations_hippocampiques(3162,3125))"
```
Le chemin doit se terminer par `alzheimer_gnn\alzheimer_gnn\__init__.py`, et le calcul doit renvoyer `(-37.0, -1.170145477545857)`. Si `unknown location` apparaît, le dossier externe est pris pour un namespace. Vérifier le dossier courant, réinstaller en editable avec la commande de l'étape 2, puis relancer. Le `pytest.ini` contient `pythonpath = alzheimer_gnn`, qui protège également les tests. Vérifier :
```bat
python scripts/05_verifier_installation.py
python -m pytest alzheimer_gnn/tests -q
```
Résultat attendu : `14 passed` (la durée varie). Si erreur, ne pas enchaîner les commandes ; copier le premier message complet. Les tests ne nécessitent pas de réseau après installation.

## 4. Reconstruire les données
```bat
python scripts/01_construire_base.py
python scripts/02_analyser.py
```
Résultat : 3 570 lignes sources ; 2 565 visites éligibles avant dédoublonnage ; 2 525 après ; 578 patients ; 1 867 paires ; 16 régions ; 0 valeur manquante. Le script 01 lit les tables originales et réécrit seulement les sorties de nettoyage. L'égalité avec la table originale V2 a été vérifiée.

## 5. Faire une inférence en direct (sans entraînement supplémentaire)
```bat
python scripts/04_demonstration.py --case 1 --model GNN
```
Le script recharge les poids et normalisations sauvegardés, applique le modèle à une paire du test et affiche les références, estimations, erreurs. Il compare également les estimations recalculées aux résultats sauvegardés. Cas 1 n'est pas choisi pour sa faible erreur ; sa référence gauche est -207 mm³ et le GNN estime environ -13,55 mm³. Tu peux changer le cas (1 à 289) et `--model` (Mediane, Ridge, RandomForest, XGBoost, MLP, GNN, Sans_aretes). Expliquer que les erreurs peuvent être importantes. Ne pas présenter les sorties comme un diagnostic.

## 6. Relancer l'entraînement
**Rapide pour l'oral :** (7 modèles, 10 époques max des réseaux, sans CV)
```bat
python scripts/03_entrainer.py --epochs 10 --folds 0 --out results/demo_rapide
```
Les résultats de ce test rapide diffèrent des résultats complets. Il ne remplace pas le benchmark. Alternative : double-cliquer `ENTRAINEMENT_RAPIDE_WINDOWS.bat` (nom de sortie unique). Le terminal affiche les meilleures époques et les métriques. Ouvrir `results/demo_rapide/DEMO.html` après la fin.

**Complet :** (60 époques maximum, arrêt anticipé, validation croisée 5 plis)
```bat
python scripts/03_entrainer.py --epochs 60 --folds 5 --out results/reexecution_complete
```
Si un dossier de sortie existe déjà et n'est pas vide, utiliser un autre nom, ex. `results/reexecution_complete_2`. Les résultats fournis à la racine de `results/` ne sont pas écrasés. Le temps de calcul dépend du CPU. Les résultats peuvent légèrement varier selon matériel et versions.

## 7. Notebooks (facultatif si le débit Internet est faible)
```bat
python -m pip install -r requirements-notebooks.txt
python -m ipykernel install --user --name alzheimer-v3 --display-name "Python (Alzheimer V3)"
python -m jupyterlab
```
Ouvrir les notebooks 01 à 05 dans l'ordre. Choisir le noyau Python (Alzheimer V3), puis Run > Run All Cells. Le notebook 04 lit le benchmark déjà exécuté ; passer `RELANCER = True` si tu veux réentraîner. Le prototype affiche l'adjacence heuristique. Les cellules utilisent directement le package installé, comme demandé dans le TP.

## 8. Alternative Conda (ne pas mélanger avec venv)
```bat
conda env create -f environment.yml
conda activate alzheimer-gnn-v3
python -m pip install -e ./alzheimer_gnn --config-settings editable_mode=compat --no-deps
python -m pytest alzheimer_gnn/tests -q
```
Cette alternative est fournie pour respecter le TP ; la voie venv est recommandée sur ton poste déjà équipé de Python 3.13. L'environnement Conda n'a pas été créé dans le conteneur de validation.

## 9. Dépannage
| Symptôme | Action |
|---|---|
| `ImportError ... unknown location` | Exécuter depuis `projet_data`, vérifier `.venv`, réinstaller avec la commande exacte et vérifier `__file__`. |
| `No module named torch` | Installer PyTorch CPU dans la même `.venv`. |
| Commande pytest concaténée (`-qpython`) | Annuler avec Ctrl+C si besoin, coller une seule commande `python -m pytest alzheimer_gnn/tests -q`. |
| `DLL load failed` | Vérifier Python 64 bits, dépendances Windows (Microsoft Visual C++ Redistributable x64) et version des paquets. |
| Dossier de sortie non vide | Choisir un autre `--out`. |
| Notebook ne trouve pas le package | Sélectionner le noyau Alzheimer V3 et vérifier l'installation editable. |
| Installation trop lente ou connexion instable | Présenter immédiatement `results/DEMO.html` sans installation ; reprendre l'installation quand possible. |

Les modèles `.joblib` et `.pt` proviennent de cette archive privée ; ne charger jamais des artefacts non fiables. Ne pas pousser les fichiers ADNI vers un dépôt public.
