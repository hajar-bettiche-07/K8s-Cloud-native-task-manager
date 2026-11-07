# Task Manager

Application CRUD de gestion de tâches (Flask + PostgreSQL), conçue pour être
conteneurisée avec Docker puis déployée sur Kubernetes (Minikube).

## Prérequis

- Ubuntu (WSL2 ou natif)
- Python 3.12 recommandé (3.14 possible si les dépendances s'installent)
- PostgreSQL (installé à l'étape 1)

## 1. Installer et préparer PostgreSQL

```bash
sudo apt update
sudo apt install -y postgresql postgresql-contrib python3 python3-venv python3-pip
sudo service postgresql start        # sous WSL2 sans systemd
```

Créer l'utilisateur et la base :

```bash
sudo -u postgres psql -c "CREATE USER taskuser WITH PASSWORD 'taskpass';"
sudo -u postgres psql -c "CREATE DATABASE taskdb OWNER taskuser;"
```

Vérifier la connexion (mot de passe : `taskpass`) :

```bash
psql -h localhost -U taskuser -d taskdb -c "SELECT 1;"
```

## 2. Configurer les variables d'environnement

```bash
cp .env.example .env
```

Modifier `.env` si besoin. Générer une clé secrète :

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Coller le résultat dans `SECRET_KEY`.

## 3. Environnement virtuel et dépendances

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Démarrer l'application

Serveur de développement :

```bash
python app/app.py
```

Ou avec Gunicorn (comme dans les futurs conteneurs) :

```bash
gunicorn --chdir app --bind 0.0.0.0:5000 --workers 2 --access-logfile - app:app
```

Les tables sont créées automatiquement au démarrage.

## 5. Accéder à l'application

- Interface : http://localhost:5000
- Health check : http://localhost:5000/health (HTTP 200 si PostgreSQL répond)

```bash
curl -i http://localhost:5000/health
```

## 6. Tester les quatre opérations CRUD

1. **Create** : cliquer sur « + Add Task », saisir un titre (obligatoire), choisir
   statut et priorité, puis « Create Task ». La tâche apparaît dans la liste.
2. **Read** : vérifier le tableau, les cartes statistiques (Total, To Do,
   In Progress, Completed) et les filtres par statut.
3. **Update** : cliquer sur « Edit », modifier un champ, puis « Save Changes ».
   Un message de confirmation s'affiche.
4. **Delete** : cliquer sur « Delete » et confirmer. La liste est actualisée.

Vérification côté base :

```bash
psql -h localhost -U taskuser -d taskdb -c "SELECT id, title, status, priority FROM tasks;"
```

Test d'erreur : envoyer un titre vide doit afficher « Title is required. ».

## 7. Arrêter l'application

- Dans le terminal de l'application : `Ctrl + C`
- Quitter l'environnement virtuel : `deactivate`
- Arrêter PostgreSQL (optionnel) : `sudo service postgresql stop`

## Notes pour Docker / Kubernetes

- L'application est sans état : toutes les données sont dans PostgreSQL.
- Toutes les instances doivent partager la même `SECRET_KEY`.
- `DATABASE_URL` est lue depuis l'environnement (futur Secret/ConfigMap).
- Pour un conteneur : `APP_HOST=0.0.0.0` (ou Gunicorn avec `--bind 0.0.0.0:5000`).
- `/health` peut servir de readiness/liveness probe.