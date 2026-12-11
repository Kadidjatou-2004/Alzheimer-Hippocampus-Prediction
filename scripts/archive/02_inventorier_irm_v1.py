"""Réindexe les séries DICOM à partir d'une archive ADNI déposée dans data/raw."""
import zipfile,re,sys
from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parents[1]
zips=list((root/"data"/"raw").glob("*Patient*.zip"))
if not zips:
    print("Archive DICOM absente: copiez l'archive originale dans data/raw/ avant ce script")
    sys.exit(0)
rows=[]
for zp in zips:
    with zipfile.ZipFile(zp) as z:
        groups={}
        for f in z.infolist():
            if not f.filename.lower().endswith(".dcm"):continue
            parts=f.filename.split("/")
            if len(parts)<6:continue
            k=tuple(parts[:5]); groups.setdefault(k,[]).append(f)
        for k,fs in sorted(groups.items()):
            m=re.search(r"_S(\d+)_I\d+\.dcm$",fs[0].filename)
            rows.append(dict(ptid=k[1],sequence=k[2],date_examen=k[3].split("_")[0],image_id=k[4],
                 loni_uid=int(m.group(1)) if m else None,fichiers_dicom=len(fs),octets=sum(f.file_size for f in fs),
                 origine_archive=zp.name,serie_dossier="/".join(k),disponible_localement=True,
                 controle_entete_dicom="non_realise"))
if rows:
    out=root/"data"/"processed"/"inventaire_irm_locales.csv"
    pd.DataFrame(rows).to_csv(out,index=False)
    print(f"Inventaire actualisé : {out}, {len(rows)} series")
