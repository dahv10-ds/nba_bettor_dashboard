import os
import logging
from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def generate_predictions(project_id):
    client = bigquery.Client(project=project_id)
    
    # ML.PREDICT genera dos columnas clave: 
    # 1. predicted_is_win (la clase con mayor probabilidad: 1 o 0)
    # 2. predicted_is_win_probs (un array/lista con las probabilidades exactas para 0 y 1)
    
    query = f"""
    CREATE OR REPLACE TABLE `{project_id}.nba_analytics.game_predictions` AS
    SELECT
        GAME_ID,
        GAME_DATE,
        TEAM_ABBREVIATION,
        MATCHUP,
        WL AS actual_result,
        predicted_is_win,
        -- Extraemos la probabilidad exacta de victoria (label = 1) del array anidado
        (SELECT prob FROM UNNEST(predicted_is_win_probs) WHERE label = 1) AS win_probability
    FROM
        ML.PREDICT(
            MODEL `{project_id}.nba_analytics.win_prediction_model`,
            (SELECT *,
                    IF(MATCHUP LIKE '% vs. %', 1, 0) AS is_home
            FROM `{project_id}.nba_analytics.team_rolling_stats`)
        )
    ORDER BY GAME_DATE DESC;
    """
    
    logger.info("Generando predicciones con ML.PREDICT...")
    try:
        query_job = client.query(query)
        query_job.result() 
        logger.info("¡Tabla 'game_predictions' creada exitosamente en nba_analytics!")
    except Exception as e:
        logger.error(f"Error al generar predicciones: {e}")
        raise

if __name__ == "__main__":
    proyecto = os.getenv("GCP_PROJECT_ID")
    generate_predictions(proyecto)