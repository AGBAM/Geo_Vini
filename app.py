import streamlit as st
import func


file=st.file_uploader('arqivo KMZ',type='kmz')
if (file is None)==False:
    datas=func.ler_kmz_complexo(file)

    box=st.selectbox('selecione o conjunto de dados',options=datas)
    st.dataframe(datas[box])
    st.download_button(label="Baixar GeoJSON",
        data=datas[box].to_json(),
        file_name=f"{box}.geojson",
        mime="application/geo+json"
    )





