"""Extraction optionnelle des 332 DICOM du ZIP, avec prévention de la traversée des chemins."""
import zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
zip_path=root/"data"/"raw"/"Alzheimer_Patient_002_S_0.zip"
if not zip_path.exists():
    raise SystemExit("Placez Alzheimer_Patient_002_S_0.zip dans data/raw/ et relancez")
dest=(root/"data"/"raw"/"dicom_extraits").resolve(); dest.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(zip_path) as z:
    for m in z.infolist():
        target=(dest/m.filename).resolve()
        if not target.is_relative_to(dest):raise ValueError("Chemin d'archive dangereux")
    z.extractall(dest)
print("DICOM extraits :", dest)
