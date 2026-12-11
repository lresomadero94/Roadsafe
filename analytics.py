import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.metrics import silhouette_score, davies_bouldin_score

def cluster(a, eps=200, minimum=5):
    a=a.copy()
    a['cluster']=DBSCAN(eps=eps,min_samples=minimum).fit_predict(a[['x_m','y_m']]) if len(a) else pd.Series(dtype=int)
    core=a[a.cluster>=0]
    k=core.cluster.nunique()
    scores=(None,None)
    if 2<=k<len(core):
        scores=(silhouette_score(core[['x_m','y_m']],core.cluster),davies_bouldin_score(core[['x_m','y_m']],core.cluster))
    return a,k,scores

def priorities(a,d,s):
    out=s[['section_id']].copy()
    out['accidents']=out.section_id.map(a.groupby('section_id').size()).fillna(0).astype(int)
    out['hotspot_accidents']=out.section_id.map(a[a.cluster>=0].groupby('section_id').size()).fillna(0).astype(int)
    out['unrepaired_severe']=out.section_id.map(d[(d.damage_severity=='Severe') & (d.repair_status=='Unrepaired')].groupby('section_id').size()).fillna(0).astype(int)
    out['priority']=np.select([(out.unrepaired_severe>0)&(out.hotspot_accidents>0), (out.unrepaired_severe>0)|(out.hotspot_accidents>0)],['High','Review'],default='Routine')
    return out.sort_values(['unrepaired_severe','hotspot_accidents'],ascending=False)
