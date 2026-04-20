import os
import time
import logging
import pandas as pd
from dotenv import load_dotenv
from nba_api.stats.endpoints import boxscoretraditionalv2
from google.cloud import bigquery # Cliente oficial de GCP

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_recent_game_ids(project_id, dataset_id, table_id, limit=10):
    """Extrae GAME_IDs desde BigQuery usando SQL."""
    client = bigquery.Client(project=project_id)
    # Aquí es donde tu SQL brilla. Traemos los IDs para procesar.
    query = f"SELECT DISTINCT GAME_ID FROM `{dataset_id}.{table_id}` LIMIT {limit}"
    
    logger.info(f"Ejecutando SQL en BigQuery para obtener {limit} IDs...")
    df_ids = client.query(query).to_dataframe()
    return df_ids['GAME_ID'].tolist()

def extract_box_scores(game_ids):
    """Itera sobre los IDs y extrae estadísticas de jugadores."""
    all_box_scores = []
    
    for gid in game_ids:
        try:
            logger.info(f"Extrayendo Box Score para el juego: {gid}")
            # Llamada a la API
            box = boxscoretraditionalv2.BoxScoreTraditionalV2(game_id=gid)
            df = box.get_data_frames()[0] # [0] es PlayerStats, [1] es TeamStats
            all_box_scores.append(df)
            
            # Control de tráfico (Rate Limit)
            time.sleep(0.6) 
            
        except Exception as e:
            logger.error(f"Error en juego {gid}: {e}")
            continue
            
    return pd.concat(all_box_scores, ignore_index=True) if all_box_scores else pd.DataFrame()

if __name__ == "__main__":
    project_id = os.getenv("GCP_PROJECT_ID")
    dataset_name = "nba_raw"
    
    # 1. Obtener IDs (R -> Python: select(GAME_ID) %>% distinct())
    ids = get_recent_game_ids(project_id, dataset_name, "games_history")
    
    if not ids:
        logger.warning("No se encontraron IDs en BigQuery.")
    else:
        # 2. Extraer
        df_final = extract_box_scores(ids)
        
        # 3. Cargar (R -> Python: dbWriteTable)
        if not df_final.empty:
            logger.info(f"Cargando {len(df_final)} filas de Box Scores a BigQuery...")
            df_final.to_gbq(
                destination_table=f"{dataset_name}.box_scores",
                project_id=project_id,
                if_exists='replace'
            )
            logger.info("¡Proceso completado!")