# Imagen base ligera con la misma versión de Python que tu .venv y Streamlit Cloud
FROM python:3.12-slim

# Evita archivos .pyc innecesarios y muestra los logs en tiempo real
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Instala dependencias primero para aprovechar la caché de capas de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copia únicamente el código de la app y el modelo serializado
COPY src/ ./src/
COPY models/ ./models/

# Puerto por defecto de Streamlit
EXPOSE 8501

# Comprobación de salud del contenedor (usando Python nativo sin instalar curl)
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')" || exit 1

# Arranca Streamlit escuchando en todas las interfaces del contenedor
CMD ["streamlit", "run", "src/app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]