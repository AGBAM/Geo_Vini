import streamlit as st
import geopandas as gpd
import func

c1,c2 = st.columns(2)

with c1:
    lines_poly=st.number_input('Linhas do df poligono',value=50)
    poly=st.file_uploader(label='poligono')
    if (poly is None)==False:
        gdf_poly=gpd.read_file(poly)
        gdf_poly=gdf_poly.head(lines_poly)
        st.dataframe(gdf_poly)
        color_poly=st.selectbox('legenda poligono',options=gdf_poly.columns)
        text_poly=st.selectbox('texto poligono',options=gdf_poly.columns)

with c2:
    lines_point=st.number_input('Linhas do df pontos',value=50)
    point=st.file_uploader(label='ponto')
    if (point is None)==False:
        gdf_point=gpd.read_file(point)
        gdf_point=gdf_point.head(lines_point)
        st.dataframe(gdf_point)
        color_point=st.selectbox('legenda ponto',options=gdf_point.columns)
        text_point=st.selectbox('texto ponto',options=gdf_point.columns)


if ((poly is None)==False) and ((point is None)==False):
    fig=func.mapa(gdf_poly,gdf_point,color_point=color_point,texto_point=text_point,color_poly=color_poly,texto_poly=text_poly)
    st.plotly_chart(fig)