# 🏀 NBA Predictive Analytics Pipeline (GCP + Python)

Este proyecto es un pipeline de datos de extremo a extremo que extrae estadísticas de la NBA, las procesa en Google Cloud, entrena un modelo de Machine Learning y visualiza las predicciones en un dashboard interactivo.

## 🛠️ Tecnologías
- **Lenguaje:** Python (nba_api, Streamlit, Pandas).
- **Infraestructura:** Google Cloud Platform (GCP).
- **Base de Datos:** BigQuery (Data Warehousing).
- **Machine Learning:** BigQuery ML (Regresión Logística).
- **Despliegue:** Docker + Google Cloud Run (Serverless).

## 🚀 Arquitectura (R4)
1. **R1 (Raw):** Extracción vía API a BigQuery.
2. **R2 (Refined):** Procesamiento y Feature Engineering mediante SQL.
3. **R3 (Analytics):** Entrenamiento de modelo predictivo nativo en BQ.
4. **R4 (Reporting):** Dashboard en Streamlit consultando BigQuery en tiempo real.