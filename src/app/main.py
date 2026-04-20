import streamlit as st
import pandas as pd
from google.cloud import bigquery
import os
from dotenv import load_dotenv

# 1. Cargar credenciales para desarrollo local
load_dotenv()

# 2. Configuración de la página web
st.set_page_config(page_title="NBA Sharp Bettor", page_icon="🏀", layout="wide")
st.title("🏀 NBA Predictions Dashboard")
st.markdown("Evaluador de pronósticos basado en **BigQuery ML**.")

# 3. Función para extraer datos de BigQuery
# El decorador @st.cache_data es vital: evita que Streamlit le cobre a GCP 
# por una consulta nueva cada vez que mueves un botón.
@st.cache_data(ttl=600) 
def load_bq_data():
    project_id = os.getenv("GCP_PROJECT_ID")
    if not project_id:
        st.error("Error: Falta el GCP_PROJECT_ID en el archivo .env")
        return pd.DataFrame()
        
    client = bigquery.Client(project=project_id)
    
    # Traemos los últimos 100 juegos para analizar
    query = f"""
    SELECT 
        GAME_DATE, MATCHUP, actual_result, predicted_is_win, win_probability
    FROM `{project_id}.nba_analytics.game_predictions`
    ORDER BY GAME_DATE DESC
    LIMIT 100
    """
    
    df = client.query(query).to_dataframe()
    
    # --- Transformaciones Rápidas (Pandas) ---
    df['GAME_DATE'] = pd.to_datetime(df['GAME_DATE']).dt.date
    df['Probabilidad'] = (df['win_probability'] * 100).round(1)
    
    # Calcular si el modelo acertó (Lógica de Negocio)
    df['Acierto'] = False
    df.loc[(df['actual_result'] == 'W') & (df['predicted_is_win'] == 1), 'Acierto'] = True
    df.loc[(df['actual_result'] == 'L') & (df['predicted_is_win'] == 0), 'Acierto'] = True
    
    return df

# 4. Cargar los datos
df_predicciones = load_bq_data()

if not df_predicciones.empty:
    
    # --- BARRA LATERAL (Filtros Interactivos) ---
    st.sidebar.header("Filtros del Modelo")
    umbral = st.sidebar.slider(
        "Umbral de Confianza Mínimo (%)", 
        min_value=50.0, max_value=100.0, value=50.0, step=1.0,
        help="Filtra las predicciones donde el modelo tiene al menos este nivel de seguridad."
    )
    
    df_filtrado = df_predicciones[df_predicciones['Probabilidad'] >= umbral]
    
    # --- KPIs (Tarjetas Superiores) ---
    st.subheader(f"Rendimiento (Confianza > {umbral}%)")
    col1, col2, col3 = st.columns(3)
    
    total_juegos = len(df_filtrado)
    col1.metric("Juegos Analizados", total_juegos)
    
    if total_juegos > 0:
        accuracy = (df_filtrado['Acierto'].mean() * 100).round(1)
        col2.metric("Accuracy (Tasa de Acierto)", f"{accuracy}%")
        
        promedio_conf = df_filtrado['Probabilidad'].mean().round(1)
        col3.metric("Confianza Promedio", f"{promedio_conf}%")
    else:
        col2.metric("Accuracy", "N/A")
        col3.metric("Confianza Promedio", "N/A")

    # --- TABLA DE DATOS VISUAL ---
    st.markdown("---")
    st.subheader("Detalle de Partidos")
    
    # Función para pintar las celdas (Verde si acierta, Rojo si falla)
    def pintar_aciertos(val):
        color = '#d4edda' if val else '#f8d7da' 
        return f'background-color: {color}'
        
    st.dataframe(
        df_filtrado[['GAME_DATE', 'MATCHUP', 'Probabilidad', 'actual_result', 'predicted_is_win', 'Acierto']]
        .style.map(pintar_aciertos, subset=['Acierto']),
        use_container_width=True
    )