from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from analytics import cluster, priorities
st.set_page_config(page_title='RoadSafe | Highway safety analytics',page_icon='🛣️',layout='wide')
ROOT=Path(__file__).parent
st.title('RoadSafe | Highway Safety Analytics')
st.caption('Lawrence C. Resomadero • BS Information Systems • Agusan del Sur State University • Capstone Project 1')
st.warning('DEMONSTRATION: bundled records and coordinates are synthetic, not actual Rosario data. The schematic is not a geographic map. Clustering does not establish accident causation.')
files={'accidents': ['accident_id','accident_date','section_id','x_m','y_m','vehicle_type','accident_severity','weather','reported_factor','nearby_active_defect_id','distance_to_defect_m'], 'road_defects':['defect_id','section_id','inspection_date','x_m','y_m','damage_type','damage_severity','repair_date','repair_status'], 'road_sections':['section_id','x_m','y_m','length_m']}
frames={}
with st.sidebar:
    st.header('Analysis controls')
    upload=st.checkbox('Upload replacement datasets')
    for name,cols in files.items():
        f=st.file_uploader(name+'.csv',type='csv',key=name) if upload else None
        if upload and f is None:
            st.info('Upload all three CSV files.'); st.stop()
        try:
            df=pd.read_csv(f if f is not None else ROOT/(name+'.csv'))
            missing=set(cols)-set(df.columns)
            if missing: raise ValueError('Missing columns: '+', '.join(sorted(missing)))
            for c in ['x_m','y_m']:
                df[c]=pd.to_numeric(df[c],errors='raise')
                if not __import__('numpy').isfinite(df[c]).all(): raise ValueError('Coordinates must be finite metric values.')
            key=cols[0]
            if df[key].isna().any() or df[key].duplicated().any(): raise ValueError('Missing or duplicate identifiers.')
            frames[name]=df
        except Exception as e:
            st.error(f'{name}: {e}'); st.stop()
    a,d,s=[frames[k] for k in files]
    if not set(a.section_id).union(d.section_id).issubset(set(s.section_id)):
        st.error('Every section ID must exist in road_sections.csv'); st.stop()
    a['accident_date']=pd.to_datetime(a.accident_date,errors='coerce')
    d['inspection_date']=pd.to_datetime(d.inspection_date,errors='coerce')
    if a.empty or a.accident_date.isna().any() or d.inspection_date.isna().any():
        st.error('Accident data must be nonempty and date fields valid.'); st.stop()
    years=sorted(a.accident_date.dt.year.unique().tolist())
    year=st.multiselect('Accident year',years,default=years)
    sections=st.multiselect('Road sections',s.section_id.tolist(),default=s.section_id.tolist())
    eps=st.slider('DBSCAN radius (meters)',25,500,200,25)
    minimum=st.slider('Minimum nearby observations',2,20,5)
    st.caption('Parameters affect hotspot results. Defect status reflects the supplied inventory, not necessarily historical status.')
if upload: st.info('Uploaded data are unverified. Use only authorized, de-identified records with coordinates in a common metric CRS. Do not upload confidential records to a public app.')
a=a[a.accident_date.dt.year.isin(year)&a.section_id.isin(sections)].copy(); d=d[d.section_id.isin(sections)].copy(); s=s[s.section_id.isin(sections)].copy()
a,k,metrics=cluster(a,eps,minimum); p=priorities(a,d,s)
a['hotspot']=a.cluster.map(lambda x:'Noise / isolated' if x<0 else f'Hotspot {x+1}')
c=st.columns(4)
for col,label,value in zip(c,['Accidents','Road defects (inventory)','DBSCAN hotspots','High-priority sections'],[len(a),len(d),k,int((p.priority=='High').sum())]): col.metric(label,value)
tabs=st.tabs(['Spatial analysis','Accident analytics','Road defects','Decision support','Model evaluation','Data & reports'])
with tabs[0]:
    st.subheader('Spatial clustering • metric coordinate schematic')
    fig=px.scatter(a,x='x_m',y='y_m',color='hotspot',hover_data=['accident_id','section_id','accident_severity'],labels={'x_m':'X (meters)','y_m':'Y (meters)'})
    fig.add_trace(go.Scatter(x=d.x_m,y=d.y_m,mode='markers',name='Road defects',marker=dict(symbol='triangle-up',size=10,color='#e8a039'),text=d.defect_id,hovertemplate='%{text}<extra>Road defect</extra>'))
    fig.update_yaxes(scaleanchor='x',scaleratio=1); st.plotly_chart(fig,use_container_width=True)
    st.caption('Defects are inventory locations. Visual proximity is not evidence of a causal link.')
with tabs[1]:
    m=a.groupby(a.accident_date.dt.to_period('M').astype(str)).size().rename('count').reset_index()
    st.plotly_chart(px.line(m,x='accident_date',y='count',markers=True,title='Monthly recorded accidents'),use_container_width=True)
    for col in ['accident_severity','vehicle_type','reported_factor','weather']:
        t=a[col].value_counts().rename_axis(col).reset_index(name='count'); st.plotly_chart(px.bar(t,x=col,y='count',title=col.replace('_',' ').title()),use_container_width=True)
    st.metric('Recorded nearby active defect matches',int(a.nearby_active_defect_id.notna().sum()))
    st.caption('Matches are supplied dataset fields, not recomputed or independently verified; blank means no recorded match.')
with tabs[2]:
    st.plotly_chart(px.histogram(d,x='damage_type',color='damage_severity',barmode='group'),use_container_width=True)
    st.dataframe(d,use_container_width=True)
with tabs[3]:
    st.subheader('Inspection priority screening')
    st.write('High: unrepaired severe defect and at least one clustered accident in the same section. Review: either condition. Routine: neither condition. These rules are illustrative, not validated risk scores.')
    st.dataframe(p,use_container_width=True)
    st.write('High-priority sections should be reviewed by qualified road engineers. Consider traffic exposure, inspection dates, repairs and other contributing factors before deciding on maintenance.')
    st.download_button('Download priority report',p.to_csv(index=False),'roadsafe_priority.csv','text/csv')
with tabs[4]:
    st.metric('Noise observations',int((a.cluster<0).sum()))
    st.metric('Silhouette score (non-noise)', 'Not applicable' if metrics[0] is None else f'{metrics[0]:.3f}')
    st.metric('Davies–Bouldin index (non-noise)','Not applicable' if metrics[1] is None else f'{metrics[1]:.3f}')
    st.caption('These metrics require at least two non-noise clusters. They measure geometry, not road safety validity.')
    rows=[]
    for radius in [max(1,eps-25),eps,eps+25]:
        aa,kk,ss=cluster(a,radius,minimum); rows.append({'radius_m':radius,'clusters':kk,'noise':int((aa.cluster<0).sum()),'silhouette':ss[0]})
    st.dataframe(pd.DataFrame(rows),use_container_width=True)
with tabs[5]:
    st.subheader('Filtered accident records and model output')
    st.dataframe(a,use_container_width=True)
    st.write('Missing values per attribute'); st.dataframe(a.isna().sum().rename('missing'))
    st.download_button('Download clustered accidents',a.to_csv(index=False),'roadsafe_clusters.csv','text/csv')
    st.download_button('Download filtered defect inventory',d.to_csv(index=False),'roadsafe_defects.csv','text/csv')
