import streamlit as st
import geopandas as gpd
import os
import plotly.express as px
import json

if 'key' not in st.session_state:
    st.session_state['key']=0
x=st.text_input('Digite os caminhos separados por |')
gerador_gdf=st.button('Gerar gdfs')


if gerador_gdf:
    st.session_state['key']=1

if st.session_state['key']==1:
    l=os.listdir(x)
    gdfs=[]
    names=[]
    for i in l:
        gdf=gpd.read_file(x+'\\'+i)
        gdfs.append(gdf)
        names.append(i.split('\\')[-1].split('.')[0])
        st.session_state['names']=names
        st.session_state['gdfs']=gdfs
    st.session_state['key']=2
        
if st.session_state['key']==2:
    gdfs=st.session_state['gdfs']
    colors=px.colors.qualitative.G10
    selecionados = {}
    for item in st.session_state['names']:
        selecionados[item] = st.checkbox(item)
    figs=[]
    k=0
    for i in selecionados:
        if selecionados[i]:
            temp=gdfs[k]
            temp['c']=st.session_state['names'][k]
            if temp.geometry.type[0]=='Point':
                fig=px.scatter_mapbox(temp,opacity=0.4, lat=temp.geometry.y, lon=temp.geometry.x,color_discrete_sequence=colors[k:k+1],color='c')
                fig.update_layout(mapbox=dict(style="carto-positron",center=dict(lat= -22.7554207, lon= -42.893121),zoom=8))
                figs.append(fig)
            else:
                fig=px.choropleth_mapbox(temp,opacity=0.4, geojson=json.loads(temp.to_json()), locations=temp.index,color_discrete_sequence=colors[k:k+1],color='c')
                fig.update_layout(mapbox=dict(style="carto-positron",center=dict(lat= -22.7554207, lon= -42.893121),zoom=8))
                figs.append(fig)
        k+=1
            
    f=figs[0]
    k=0
    for z in figs[1:]:
        for trace in z.data:
            try:
                trace.marker.size = 15
                trace.marker.color = colors[k:k+1][0]
                f.add_trace(trace)
            except:
                f.add_trace(trace)
        k=k+1
    #f.update_geos(scope='world', center=dict(lat= -22.7554207, lon= -42.893121), projection_scale=10, visible=True,lataxis_range=[-25,-20], lonaxis_range=[-45,-40])
    f.update_layout(mapbox=dict(style="carto-positron",center=dict(lat= -22.7554207, lon= -42.893121),zoom=8))
    st.plotly_chart(f)
    st.write(len(figs))

    
