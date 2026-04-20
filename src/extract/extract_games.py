import os
import sys
import logging
from dotenv import load_dotenv
from nba_api.stats.endpoints import leaguegamefinder
import pandas as pd

# Cargar variables del archivo .env (Credenciales y Project ID)
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

def extract_nba_games():
    """Extrae el histórico de partidos de la NBA y devuelve un DataFrame."""
    logger.info("Iniciando extracción de histórico de juegos...")
    gamefinder = leaguegamefinder.LeagueGameFinder(season_nullable='2023-24', league_id_nullable='00', season_type_nullable='Regular Season')
    games_df = gamefinder.get_data_frames()[0]
    
    games_df['GAME_DATE'] = pd.to_datetime(games_df['GAME_DATE'])
    games_df = games_df.sort_values(by='GAME_DATE', ascending=False)
    
    columnas_interes = ['GAME_ID', 'GAME_DATE', 'TEAM_ABBREVIATION', 'MATCHUP', 'WL', 'PTS']
    logger.info(f"Extracción finalizada. Filas: {len(games_df)}")
    
    return games_df[columnas_interes]

def load_to_bigquery(df, project_id, dataset_id, table_id):
    """Carga un DataFrame a BigQuery (Equivalente a DBI::dbWriteTable en R)."""
    destination = f"{dataset_id}.{table_id}"
    logger.info(f"Iniciando carga a BigQuery en la tabla: {destination}...")
    
    try:
        df.to_gbq(
            destination_table=destination,
            project_id=project_id,
            if_exists='replace', # Por ahora sobreescribimos. Luego haremos inserciones incrementales (append).
        )
        logger.info("¡Carga a BigQuery completada con éxito!")
    except Exception as e:
        logger.error(f"Error crítico al cargar a BigQuery: {e}")
        raise

if __name__ == "__main__":
    # 1. Ejecutar Extracción
    df_juegos = extract_nba_games()
    
    # 2. Validar configuración
    project_id = os.getenv("GCP_PROJECT_ID")
    if not project_id or project_id == "tu-proyecto-nba-123":
        logger.error("Por favor, pon tu ID de proyecto real en el archivo .env")
        sys.exit(1)
        
    # 3. Ejecutar Carga a la nube
    dataset_name = "nba_raw"
    table_name = "games_history"
    
    load_to_bigquery(df_juegos, project_id, dataset_name, table_name)