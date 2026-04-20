# 1. Usar una versión ligera de Python oficial
FROM python:3.11-slim

# 2. Definir el directorio de trabajo dentro del contenedor
WORKDIR /app

# 3. Copiar e instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copiar todo el código fuente de la carpeta src
COPY src/ /app/src/

# 5. Configurar variables de entorno para Cloud Run (Usa el puerto 8080 por defecto)
ENV PORT=8080
EXPOSE 8080

# 6. El comando que se ejecuta al encender el contenedor
CMD ["streamlit", "run", "src/app/main.py", "--server.port=8080", "--server.address=0.0.0.0"]