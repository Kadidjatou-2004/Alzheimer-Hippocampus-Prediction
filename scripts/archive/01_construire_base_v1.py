"""Pipeline reproductible. Depuis la racine projet_data : python scripts/01_construire_base.py"""
from pathlib import Path
import sys,json,sqlite3
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "alzheimer_gnn"))
import pandas as pd
from alzheimer_gnn.config import RAW_DIR,PROCESSED_DIR,CLEAN_DIR,FIGURES_DIR,ROOT
from alzheimer_gnn.data import charger_tables,construire_visites,nettoyer_visites,construire_paires

PROCESSED_DIR.mkdir(parents=True,exist_ok=True);CLEAN_DIR.mkdir(parents=True,exist_ok=True)
FIGURES_DIR.mkdir(parents=True,exist_ok=True)
roster,free,dx=charger_tables(RAW_DIR)
visites=construire_visites(roster,free)
visites.to_csv(PROCESSED_DIR/"mesures_longitudinales_toutes_visites.csv",index=False)
valid=nettoyer_visites(visites)
valid.to_csv(CLEAN_DIR/"visites_qc_pass.csv",index=False)
paires=construire_paires(valid,"consecutives")
paires.to_csv(CLEAN_DIR/"paires_consecutives.csv",index=False)
paires_ref=construire_paires(valid,"premiere_vers_suivi")
paires_ref.to_csv(CLEAN_DIR/"paires_reference_suivi.csv",index=False)

# Separate diagnoses: DO NOT merge sc with bl blindly, and do not interpret this as an MRI diagnosis.
dia=dx[["RID","PTID","VISCODE2","EXAMDATE","DIAGNOSIS"]].copy()
dia.columns=["rid","ptid","viscode2","date_evaluation","diagnostic_code"]
dia.to_csv(PROCESSED_DIR/"diagnostics_visites.csv",index=False)
cohorte=valid.groupby(["rid","ptid"],as_index=False).agg(nb_visites_valides=("date_irm","size"),date_premiere=("date_irm","min"),date_derniere=("date_irm","max"))
cohorte["nb_paires_possibles"]=cohorte.nb_visites_valides.clip(lower=1)-1
cohorte.to_csv(CLEAN_DIR/"cohorte_participants.csv",index=False)

# Pilot patient selection: exact sc + m12 with QC Pass; same scan-field strength.
sc=valid.loc[valid.viscode2=="sc"].drop_duplicates("rid")
m12=valid.loc[valid.viscode2=="m12"].drop_duplicates("rid")
pilot=sc.merge(m12,on="rid",suffixes=("_t0","_t1"),validate="one_to_one")
pilot=pilot.loc[(pilot.intensite_champ_tesla_t0==pilot.intensite_champ_tesla_t1) &
                (pilot.date_irm_t0 < pilot.date_irm_t1)].copy()
pilot["jours_entre_visites"]=(pd.to_datetime(pilot.date_irm_t1)-pd.to_datetime(pilot.date_irm_t0)).dt.days
pilot=pilot.loc[pilot.jours_entre_visites.between(240,600)].copy()
pilot=pilot.sort_values("rid")
first=pilot.loc[pilot.rid==295]
rest=pilot.loc[pilot.rid!=295].head(20-len(first))
pilot=pd.concat([first,rest],ignore_index=True)
pilot_out=pd.DataFrame({"ptid":pilot.ptid_t0,"rid":pilot.rid,"visite_t0":"sc","visite_t1":"m12",
 "date_t0":pilot.date_irm_t0,"date_t1":pilot.date_irm_t1,"loni_uid_t0":pilot.loni_uid_t0,
 "loni_uid_t1":pilot.loni_uid_t1,"champ_tesla":pilot.intensite_champ_tesla_t0,"qc_t0":pilot.overall_qc_t0,
 "qc_t1":pilot.overall_qc_t1,"jours_entre_visites":pilot.jours_entre_visites,
 "volume_gauche_t0_mm3":pilot.hippocampe_gauche_mm3_t0,"volume_gauche_t1_mm3":pilot.hippocampe_gauche_mm3_t1,
 "volume_droit_t0_mm3":pilot.hippocampe_droit_mm3_t0,"volume_droit_t1_mm3":pilot.hippocampe_droit_mm3_t1})
pilot_out["irm_t0_telechargee"]=pilot_out.rid.eq(295)
pilot_out["irm_t1_telechargee"]=pilot_out.rid.eq(295)
pilot_out.to_csv(CLEAN_DIR/"selection_pilote_20_patients_IRM_a_telecharger.csv",index=False)

# Presentable SQLite database with clear relational tables, without raw DICOM pixels.
with sqlite3.connect(ROOT/"data"/"base_alzheimer_adni.sqlite") as db:
    roster[["RID","PTID"]].drop_duplicates().rename(columns={"RID":"rid","PTID":"ptid"}).to_sql("patients",db,index=False,if_exists="replace")
    valid.to_sql("visites_anatomiques",db,index=False,if_exists="replace")
    dia.to_sql("evaluations_diagnostiques",db,index=False,if_exists="replace")
    paires.to_sql("paires_consecutives",db,index=False,if_exists="replace")
    paires_ref.to_sql("paires_reference_suivi",db,index=False,if_exists="replace")
    pilot_out.to_sql("selection_pilote_irm",db,index=False,if_exists="replace")
    manifest_path=PROCESSED_DIR/"inventaire_irm_locales.csv"
    if manifest_path.exists():
        pd.read_csv(manifest_path).to_sql("irm_locales",db,index=False,if_exists="replace")
    db.execute('CREATE INDEX IF NOT EXISTS idx_visites_rid ON visites_anatomiques (rid)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_paires_rid ON paires_reference_suivi (rid)')
    db.execute('CREATE INDEX IF NOT EXISTS idx_diagn_rid ON evaluations_diagnostiques (rid)')

summary={"source_roster_lignes":int(len(roster)),"source_roster_participants":int(roster.RID.nunique()),
"source_dxsum_lignes":int(len(dx)),"source_dxsum_participants":int(dx.RID.nunique()),
"source_ucsffsl_lignes":int(len(free)),"source_ucsffsl_participants":int(free.RID.nunique()),
"visites_pass_avant_dedoublonnage":int(visites.eligible_qc.sum()),
"visites_nettoyees":int(len(valid)),"participants_visites_qc":int(valid.rid.nunique()),
"participants_avec_au_moins_deux_visites":int((cohorte.nb_visites_valides>=2).sum()),
"paires_consecutives":int(len(paires)),"paires_reference_suivi":int(len(paires_ref)),
"participants_pilote":int(len(pilot_out)),"paires_irm_locales_reellement_telechargees":1}
(ROOT/"data"/"statistiques_cohorte.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
fig,ax=plt.subplots(figsize=(9,4.5))
labels=["ROSTER: patients","UCSFFSL: patients","QC Pass: patients","Deux visites QC Pass","Paires consécutives"]
vals=[summary['source_roster_participants'],summary['source_ucsffsl_participants'],summary['participants_visites_qc'],summary['participants_avec_au_moins_deux_visites'],summary['paires_consecutives']]
ax.barh(labels[::-1],vals[::-1]); ax.set_xlabel("Nombre (patients ou paires selon la ligne)")
for i,v in enumerate(vals[::-1]):ax.text(v+max(vals)*.015,i,f"{v:,}".replace(","," "),va="center")
ax.set_xlim(0,max(vals)*1.17); ax.set_title("Cohorte ADNI — données disponibles et première sélection")
fig.tight_layout();fig.savefig(FIGURES_DIR/"01_effectifs_cohorte.png",dpi=165);plt.close(fig)
fig,ax=plt.subplots(figsize=(8.5,4.5))
y=paires.annees_entre_visites;ax.hist(y, bins=30);ax.set_xlabel("Intervalle entre deux visites consécutives (années)");ax.set_ylabel("Nombre de paires")
ax.set_title("Distribution des intervalles de suivi — paires QC Pass")
fig.tight_layout();fig.savefig(FIGURES_DIR/"02_intervalles_suivi.png",dpi=165);plt.close(fig)
fig,ax=plt.subplots(figsize=(8.5,4.5))
ex=paires_ref.loc[(paires_ref.ptid=="002_S_0295") & (paires_ref.visite_t1=="m12")]
if len(ex):
 e=ex.iloc[0];t0=[e.volume_gauche_t0_mm3,e.volume_droit_t0_mm3];t1=[e.volume_gauche_t1_mm3,e.volume_droit_t1_mm3]
 xx=np.arange(2);ww=.35
 ax.bar(xx-ww/2,t0,ww,label="T0 (2006)");ax.bar(xx+ww/2,t1,ww,label="T1 (2007)")
 ax.set_xticks(xx,["Hippocampe gauche","Hippocampe droit"]);ax.set_ylabel("Volume (mm³)");ax.legend()
 ax.set_title("Exemple réel : 002_S_0295 — mesures FreeSurfer")
 fig.tight_layout();fig.savefig(FIGURES_DIR/"03_patient_295_hippocampes.png",dpi=165)
plt.close(fig)
print(json.dumps(summary,ensure_ascii=False,indent=2))
