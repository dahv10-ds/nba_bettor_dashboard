import os
import logging
from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_rolling_features(project_id):
    client = bigquery.Client(project=project_id)
    
    query = f"""
    CREATE OR REPLACE TABLE `{project_id}.nba_analytics.team_rolling_stats` AS
    WITH TeamGames AS (
        SELECT 
            GAME_ID,
            GAME_DATE,
            TEAM_ABBREVIATION,
            MATCHUP,
            PTS,
            WL
        FROM `{project_id}.nba_raw.games_history`
    )
    SELECT 
        GAME_ID,
        GAME_DATE,
        TEAM_ABBREVIATION,
        MATCHUP,
        WL,
        PTS AS actual_pts,
        AVG(PTS) OVER (
            PARTITION BY TEAM_ABBREVIATION 
            ORDER BY GAME_DATE 
            ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING
        ) AS rolling_5g_pts
    FROM TeamGames
    ORDER BY TEAM_ABBREVIATION, GAME_DATE DESC;
    """
    
    logger.info("Ejecutando transformación SQL en BigQuery (Feature Engineering)...")
    try:
        query_job = client.query(query)
        query_job.result() 
        logger.info("¡Tabla 'team_rolling_stats' creada exitosamente en nba_analytics!")
    except Exception as e:
        logger.error(f"Error al ejecutar la consulta: {e}")
        raise

if __name__ == "__main__":
    proyecto = os.getenv("GCP_PROJECT_ID")
    create_rolling_features(proyecto)