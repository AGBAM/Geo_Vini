import zipfile
import tempfile
from pathlib import Path
import geopandas as gpd
import fiona
import streamlit as st
import json
import plotly.graph_objects as go
import plotly.express as px

@st.cache
def ler_kmz_complexo(arquivo_kmz):
    """
    Extrai KMZ e lê todas as camadas de forma robusta
    """
    # Criar diretório temporário
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Extrair KMZ
        print("Extraindo KMZ...")
        with zipfile.ZipFile(arquivo_kmz, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        
        # Encontrar arquivo KML
        kml_files = list(Path(temp_dir).glob('**/*.kml'))
        
        if not kml_files:
            print("Nenhum KML encontrado no KMZ")
            return {}
        
        kml_path = str(kml_files[0])
        print(f"KML encontrado: {Path(kml_path).name}\n")
        
        # Listar camadas
        layers = fiona.listlayers(kml_path)
        print(f"Total de camadas: {len(layers)}\n")
        
        # Ler cada camada
        gdfs = {}
        erros = []
        
        for i, layer in enumerate(layers):
            try:
                gdf = gpd.read_file(kml_path, driver='KML', layer=layer)
                
                if len(gdf) > 0:
                    gdfs[layer] = gdf
                    print(f"✓ [{i+1}/{len(layers)}] {layer}: {len(gdf)} features")
                else:
                    print(f"○ [{i+1}/{len(layers)}] {layer}: vazia")
                    
            except Exception as e:
                erros.append((layer, str(e)))
                print(f"✗ [{i+1}/{len(layers)}] {layer}: ERRO")
        
        print(f"\n{'='*60}")
        print(f"RESUMO:")
        print(f"Camadas lidas com sucesso: {len(gdfs)}")
        print(f"Camadas com erro: {len(erros)}")
        print(f"{'='*60}\n")
        
        if erros and len(erros) < 10:
            print("Erros detalhados:")
            for camada, erro in erros[:5]:
                print(f"  - {camada}: {erro}")
        
        return gdfs
        
    finally:
        # Limpar arquivos temporários
        import shutil
        try:
            shutil.rmtree(temp_dir)
        except:
            pass



def mapa(gdf_poligonos,gdf_pontos,color_point,texto_point,color_poly,texto_poly):
    # --- Carrega os dados (ajuste conforme sua fonte) ---

    # --- Converte para GeoJSON ---
    geojson_poligonos = json.loads(gdf_poligonos.to_json())

    lats = gdf_pontos.geometry.y
    lons = gdf_pontos.geometry.x

    fig_poligonos = px.choropleth_map(
    gdf_poligonos,
    geojson=geojson_poligonos,
    locations=gdf_poligonos.index,
    color_discrete_sequence=px.colors.qualitative.G10,
    opacity=0.4,
    map_style="carto-positron",
    custom_data=texto_poly,
    color=color_poly
)
    fig_pontos = px.scatter_map(
    gdf_pontos,
    lat=gdf_pontos.geometry.y,
    lon=gdf_pontos.geometry.x,
    color_discrete_sequence=["tomato"],
    opacity=0.7,
    custom_data=texto_point,
    color=color_point
    #hover_name="nome_da_coluna",  # ajuste para sua coluna
)

# --- Combina as duas camadas ---
    for trace in fig_pontos.data:
        trace.marker.size = 15
        fig_poligonos.add_trace(trace)

    fig_poligonos.update_layout(
        legend=dict(x=0.01, y=0.99),
        margin=dict(l=0, r=0, t=30, b=0),
        height=600,
        map=dict(
            center=dict(
                lat=gdf_pontos.geometry.y.mean(),
                lon=gdf_pontos.geometry.x.mean()
            ),
            zoom=10
        )
    )
    fig_poligonos.update_layout(showlegend=False)
    
    return fig_poligonos