# Démarrage Windows (Invite de commandes cmd)
1. Extraire le ZIP dans un dossier privé. Ouvrir `projet_data` dans l'Explorateur. Cliquer sur la barre d'adresse, saisir `cmd`, Entrée.
2. Installer Python 3.13 64 bits si nécessaire (python.org), puis vérifier `py -3.13 --version`.
3. Exécuter les commandes une par une :
```bat
py -3.13 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements-ml.txt
python -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -e alzheimer_gnn
python -c "import torch, pandas, sklearn; print(torch.__version__)"
python -m pytest alzheimer_gnn/tests -q
python -m jupyterlab
```
Dans JupyterLab, ouvrir `notebooks/03-base-ml.ipynb`, puis `04-analyse-exploratoire-ml.ipynb`, puis `05-entrainement-gnn.ipynb`. Choisir le kernel Python 3 (ipykernel), puis Run > Run All Cells dans chacun. Les notebooks ne nécessitent pas de réseau après installation.
Alternative en terminal (ne pas faire les deux si le temps manque) : `python scripts/04_experimenter_gnn.py`.
Les résultats inclus ont été obtenus sous Linux, Python 3.13.5 et PyTorch 2.10.0 CPU. Les commandes Windows n'ont pas été testées sur le PC de l'étudiant. Les résultats peuvent légèrement varier selon plateforme.
