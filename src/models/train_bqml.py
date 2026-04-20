import os
import logging
from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def train_bqml_model(project_id):
    client = bigquery.Client(project=project_id)
    
    # Este SQL entrena y guarda el modelo predictivo dentro de BigQuery
    query = f"""
    CREATE OR REPLACE MODEL `{project_id}.nba_analytics.win_prediction_model`
    OPTIONS(
        model_type='logistic_reg', 
        input_label_cols=['is_win'],
        data_split_method='AUTO_SPLIT' -- Separa automáticamente en Train y Test
    ) AS
    SELECT 
        -- Variable a predecir (Target): 1 si gana, 0 si pierde
        IF(WL = 'W', 1, 0) AS is_win,
        
        -- Feature 1: El rendimiento reciente del equipo
        rolling_5g_pts,
        
        -- Feature 2: Ventaja de localía. 
        -- En nba_api 'vs.' es local, '@' es visitante.
        IF(MATCHUP LIKE '% vs. %', 1, 0) AS is_home
        
    FROM `{project_id}.nba_analytics.team_rolling_stats`
    WHERE rolling_5g_pts IS NOT NULL AND WL IS NOT NULL;
    """
    
    logger.info("Iniciando entrenamiento del modelo en BigQuery ML...")
    try:
        query_job = client.query(query)
        # Esto puede tardar entre 30 segundos y 1 minuto. BigQuery está entrenando.
        query_job.result() 
        logger.info("¡Entrenamiento finalizado! Modelo 'win_prediction_model' guardado en BigQuery.")
    except Exception as e:
        logger.error(f"Error al entrenar el modelo: {e}")
        raise

if __name__ == "__main__":
    proyecto = os.getenv("GCP_PROJECT_ID")
    train_bqml_model(proyecto)