# 1. Image de base avec Python
FROM python:3.12-slim

# 2. Dossier de travail dans le conteneur
WORKDIR /app

# 3. Copier la liste des dépendances
COPY requirements.txt .

# 4. Installer les dépendances Python
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copier le code de notre application
COPY app/ ./app/

# 6. Documenter le port utilisé par Flask
EXPOSE 5000

# 7. Démarrer l'application avec Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app.app:app"]
