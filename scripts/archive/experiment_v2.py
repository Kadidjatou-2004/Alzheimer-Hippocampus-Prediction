"""Prototype rétrospectif UCSFFSL (volumes, pas voxels)."""
from pathlib import Path
import json, copy
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import torch
from torch import nn
ROOT=Path(__file__).resolve().parents[2]
REGIONS=[('ST12SV','Amygdale G'),('ST71SV','Amygdale D'),('ST16SV','Caudé G'),('ST75SV','Caudé D'),('ST42SV','Pallidum G'),('ST101SV','Pallidum D'),('ST53SV','Putamen G'),('ST112SV','Putamen D'),('ST61SV','Thalamus G'),('ST120SV','Thalamus D'),('ST37SV','Ventricule latéral G'),('ST96SV','Ventricule latéral D'),('ST30SV','Ventricule inférieur G'),('ST89SV','Ventricule inférieur D'),('ST11SV','Accumbens G'),('ST70SV','Accumbens D')]
COLS=[r[0] for r in REGIONS]; TARGETS=['delta_gauche_mm3','delta_droit_mm3']; FEATURES=[f'{c}_{t}' for c in COLS for t in ['t0','t1']]

def prepare():
    raw=ROOT/'data/raw'; fs=pd.read_csv(raw/'UCSFFSL_02_01_16_29Oct2026.csv',low_memory=False)
    roster=pd.read_csv(raw/'ROSTER_29Oct2026.csv')[['RID','PTID']].drop_duplicates()
    df=fs.merge(roster,on='RID',how='inner',validate='many_to_one'); df['EXAMDATE']=pd.to_datetime(df.EXAMDATE,errors='coerce')
    numeric=COLS+['ST29SV','ST88SV','FLDSTRENG'];df[numeric]=df[numeric].apply(pd.to_numeric,errors='coerce')
    mask=df.STATUS.eq('complete') & df.OVERALLQC.eq('Pass') & df.EXAMDATE.notna() & df.LONIUID.notna() & df.FLDSTRENG.eq(1.5) & df[numeric].gt(0).all(axis=1) & np.isfinite(df[numeric]).all(axis=1)
    v=df.loc[mask].copy();n_qc=len(v);v=v.loc[~v.duplicated(['RID','EXAMDATE'],keep=False)].sort_values(['RID','EXAMDATE'])
    rows=[]
    for rid,g in v.groupby('RID'):
        for (_,a),(_,b) in zip(g.iloc[:-1].iterrows(),g.iloc[1:].iterrows()):
            row={'rid':int(rid),'ptid':a.PTID,'date_t0':a.EXAMDATE.date().isoformat(),'date_t1':b.EXAMDATE.date().isoformat(),'loni_uid_t0':int(a.LONIUID),'loni_uid_t1':int(b.LONIUID),'jours_entre_visites':(b.EXAMDATE-a.EXAMDATE).days}
            for c in COLS:
                row[f'{c}_t0']=float(a[c]);row[f'{c}_t1']=float(b[c])
            for c,side in [('ST29SV','gauche'),('ST88SV','droit')]:
                row[f'volume_{side}_t0_mm3']=float(a[c]);row[f'volume_{side}_t1_mm3']=float(b[c]);row[f'delta_{side}_mm3']=float(b[c]-a[c])
            rows.append(row)
    p=pd.DataFrame(rows);p.to_csv(ROOT/'data/cleaned/paires_ml.csv',index=False)
    stats={'lignes_freesurfer':len(fs),'patients_freesurfer':int(fs.RID.nunique()),'visites_qc':n_qc,'visites_ambigues_exclues':n_qc-len(v),'visites_retenues':len(v),'patients_paires':int(p.rid.nunique()),'paires_ml':len(p),'regions':len(COLS)}
    (ROOT/'data/statistiques_ml.json').write_text(json.dumps(stats,indent=2));print(stats);return p

def plot_save(fig,name):
    fig.tight_layout();fig.savefig(ROOT/'notebooks/figures'/name,dpi=150);plt.close(fig)

def explore(p):
    print(p[['jours_entre_visites']+TARGETS].describe().round(2));print('Valeurs manquantes:',int(p.isna().sum().sum()))
    fig,ax=plt.subplots();ax.hist(p.jours_entre_visites,bins=30);ax.set(xlabel='Intervalle (jours)',ylabel='Paires',title='Durées de suivi');plot_save(fig,'04_durees_ml.png')
    fig,ax=plt.subplots();ax.hist(p[TARGETS[0]],bins=40,alpha=.65,label='Gauche');ax.hist(p[TARGETS[1]],bins=40,alpha=.65,label='Droit');ax.set(xlabel='Variation (mm³)',ylabel='Paires',title='Variations hippocampiques');ax.legend();plot_save(fig,'05_cibles_ml.png')
    return p[['jours_entre_visites']+TARGETS].describe()

def adjacency():
    n=len(COLS);a=np.eye(n,dtype=np.float32)
    for i in range(0,n,2):
        a[i,i+1]=a[i+1,i]=1
        if i+2<n:
            for s in [0,1]:a[i+s,i+s+2]=a[i+s+2,i+s]=1
    deg=a.sum(1)**-.5;return torch.tensor(deg[:,None]*a*deg[None,:])

class RegionGNN(nn.Module):
    def __init__(self,a):
        super().__init__();self.register_buffer('a',a);n=a.shape[0];self.fc1=nn.Linear(3+n,32);self.fc2=nn.Linear(32,24);self.head=nn.Sequential(nn.Linear(n*24+1,64),nn.ReLU(),nn.Dropout(.15),nn.Linear(64,2))
    def forward(self,x,dt):
        h=torch.relu(self.fc1(self.a@x));h=torch.relu(self.fc2(self.a@h));return self.head(torch.cat([h.flatten(1),dt],dim=1))

def train(p,epochs=60):
    out=ROOT/'results';out.mkdir(exist_ok=True);torch.set_num_threads(2);torch.manual_seed(42)
    ids=np.sort(p.rid.unique());trid,tmp=train_test_split(ids,test_size=.3,random_state=42);vaid,teid=train_test_split(tmp,test_size=.5,random_state=42);groups=[trid,vaid,teid];assert not any(set(groups[i])&set(groups[j]) for i,j in [(0,1),(0,2),(1,2)])
    tr,va,te=[p.rid.isin(g).to_numpy() for g in groups];stats={s:{'patients':len(g),'paires':int(m.sum())} for s,g,m in zip(['train','validation','test'],groups,[tr,va,te])};print(stats);(out/'effectifs_split.json').write_text(json.dumps(stats,indent=2));pd.DataFrame({'rid':np.concatenate(groups),'ensemble':np.repeat(['train','validation','test'],[len(g) for g in groups])}).to_csv(out/'split_patients.csv',index=False)
    raw=p[FEATURES].to_numpy(np.float32).reshape(-1,len(COLS),2);raw=np.concatenate([raw,raw[:,:,1:2]-raw[:,:,0:1]],axis=2);sc=StandardScaler().fit(raw[tr].reshape(-1,len(COLS)*3));z=sc.transform(raw.reshape(-1,len(COLS)*3)).reshape(raw.shape).astype(np.float32)
    dt=p[['jours_entre_visites']].to_numpy(np.float32);ds=StandardScaler().fit(dt[tr]);dt=ds.transform(dt).astype(np.float32);y=p[TARGETS].to_numpy(np.float32);ys=StandardScaler().fit(y[tr]);yz=ys.transform(y).astype(np.float32)
    tab=np.concatenate([z.reshape(len(z),-1),dt],axis=1);identity=np.broadcast_to(np.eye(len(COLS),dtype=np.float32),(len(z),len(COLS),len(COLS)));x,dd,yy=map(torch.tensor,(np.concatenate([z,identity],axis=2),dt,yz));records=[];preds={};histories={}
    def record(name,pr):
        preds[name]=pr
        for i,side in enumerate(['gauche','droit']):records.append(dict(modele=name,cote=side,MAE_mm3=mean_absolute_error(y[te,i],pr[:,i]),RMSE_mm3=np.sqrt(mean_squared_error(y[te,i],pr[:,i])),R2=r2_score(y[te,i],pr[:,i])))
    record('Mediane train',np.broadcast_to(np.median(y[tr],axis=0),(int(te.sum()),2)));ridge=Ridge(alpha=10).fit(tab[tr],yz[tr]);record('Ridge',ys.inverse_transform(ridge.predict(tab[te])))
    for name,a in [('GNN',adjacency()),('Sans_aretes',torch.eye(len(COLS)))]:
        torch.manual_seed(42);model=RegionGNN(a);opt=torch.optim.Adam(model.parameters(),lr=.001,weight_decay=.0001);loss_fn=nn.MSELoss();loader=torch.utils.data.DataLoader(torch.utils.data.TensorDataset(x[tr],dd[tr],yy[tr]),batch_size=64,shuffle=True,generator=torch.Generator().manual_seed(42));best=float('inf');hist=[];stale=0
        for epoch in range(1,epochs+1):
            model.train();total=0
            for xb,db,yb in loader:
                opt.zero_grad();loss=loss_fn(model(xb,db),yb);loss.backward();opt.step();total+=loss.item()*len(xb)
            model.eval()
            with torch.no_grad():vl=loss_fn(model(x[va],dd[va]),yy[va]).item()
            hist.append(dict(epoch=epoch,train_mse_standardisee=total/int(tr.sum()),validation_mse_standardisee=vl))
            if vl<best-1e-5:best=vl;state=copy.deepcopy(model.state_dict());best_epoch=epoch;stale=0
            else:stale+=1
            if stale>=12:break
        model.load_state_dict(state);model.eval()
        with torch.no_grad():record(name,ys.inverse_transform(model(x[te],dd[te]).numpy()))
        histories[name]=pd.DataFrame(hist);histories[name].to_csv(out/f'historique_{name}.csv',index=False);torch.save(dict(state_dict=state,regions=REGIONS,feature_mean=sc.mean_.tolist(),feature_scale=sc.scale_.tolist(),days_mean=ds.mean_.tolist(),days_scale=ds.scale_.tolist(),target_mean=ys.mean_.tolist(),target_scale=ys.scale_.tolist(),best_epoch=best_epoch),out/f'{name}.pt');print(name,'meilleure époque',best_epoch)
    metrics=pd.DataFrame(records);metrics.to_csv(out/'metriques_test.csv',index=False);print(metrics.round(2).to_string(index=False))
    fig,ax=plt.subplots();h=histories['GNN'];ax.plot(h.epoch,h.train_mse_standardisee,label='Train');ax.plot(h.epoch,h.validation_mse_standardisee,label='Validation');ax.set(xlabel='Époque',ylabel='MSE standardisée',title='Apprentissage GNN');ax.legend();plot_save(fig,'06_apprentissage_gnn.png')
    fig,ax=plt.subplots(figsize=(9,4));metrics.pivot(index='modele',columns='cote',values='MAE_mm3').plot.bar(ax=ax,rot=0);ax.set(ylabel='MAE (mm³)',title='Comparaison sur test');plot_save(fig,'07_mae_test.png')
    fig,ax=plt.subplots();pr=preds['GNN'];ax.scatter(y[te,0],pr[:,0],alpha=.5,s=14,label='Gauche');ax.scatter(y[te,1],pr[:,1],alpha=.5,s=14,label='Droit');lim=[min(y[te].min(),pr.min()),max(y[te].max(),pr.max())];ax.plot(lim,lim,'--');ax.set(xlabel='Référence (mm³)',ylabel='Estimation (mm³)',title='GNN sur test');ax.legend();plot_save(fig,'08_predictions_gnn.png')
    return metrics
