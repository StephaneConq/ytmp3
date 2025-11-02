# --- Étape 1 : image de base légère avec Python ---
FROM python:3.11-slim

# Empêche Python de générer des fichiers .pyc et de bufferiser stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# --- Étape 2 : installation des dépendances système ---
# ffmpeg pour la conversion audio/vidéo
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# --- Étape 3 : création du répertoire de travail ---
WORKDIR /app

# --- Étape 4 : installation des dépendances Python ---
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY .env .

# --- Étape 5 : copie du code source ---
COPY . .

# --- Étape 6 : exposer le port ---
EXPOSE 8080

# --- Étape 7 : commande de lancement pour Cloud Run ---
# (Cloud Run attend que le service écoute sur $PORT)
ENV PORT=8080
CMD exec uvicorn main:app --host 0.0.0.0 --port $PORT
