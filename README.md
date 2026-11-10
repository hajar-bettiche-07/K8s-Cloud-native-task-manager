
# Cloud-Native Task Manager
### Déploiement et orchestration avec Docker & Kubernetes

## Présentation

Ce projet consiste à conteneuriser et déployer une application de gestion de tâches (Flask/PostgreSQL) dans un environnement Kubernetes local avec **Minikube**.

L'objectif principal est de mettre en pratique les concepts de **conteneurisation, orchestration, persistance des données, scalabilité et auto-réparation des Pods**.

## Architecture

L'application repose sur deux composants :
- **Flask :** application web conteneurisée avec Docker.
- **PostgreSQL :** base de données avec stockage persistant.

L'orchestration est assurée par Kubernetes à travers des Deployments, Services et PersistentVolumeClaims (PVC).

```mermaid
flowchart TB
    U["Utilisateur"] --> S["Service Flask"]

    subgraph K8S["Cluster Kubernetes - Minikube"]
        S --> F["Flask Deployment - 3 Pods"]
        F --> DB["Service PostgreSQL"]
        DB --> P["PostgreSQL Pod"]
        P --> PVC[("PersistentVolumeClaim - 1 GiB")]
    end
```

## Technologies utilisées

| Domaine | Technologies |
|---|---|
| Application | Python, Flask, PostgreSQL |
| Conteneurisation | Docker, Docker Compose |
| Orchestration | Kubernetes, Minikube, kubectl |
| Configuration | YAML, Kubernetes Secrets |
| Stockage | Docker Volumes, Kubernetes PVC |
| Versioning | Git, GitHub |

## Réalisations techniques

- Conteneurisation de l'application et de PostgreSQL avec Docker et Docker Compose.
- Déploiement des composants sur Kubernetes via des manifests YAML.
- Configuration des **Deployments et Services** pour assurer la communication inter-services.
- Mise en place d'un **PVC** pour la persistance des données PostgreSQL.
- Configuration des **readiness et liveness probes** pour surveiller l'état de l'application.
- Mise à l'échelle horizontale de Flask de **1 à 3 Pods**.
- Validation du **self-healing Kubernetes** par suppression d'un Pod et recréation automatique.

## Tests et résultats

| Test | Résultat |
|---|---|
| Déploiement Docker Compose | Réussi |
| Déploiement Kubernetes | Réussi |
| Persistance des données | Validée |
| Scaling horizontal (3 Pods) | Validé |
| Recréation automatique des Pods | Validée |
| Accès à l'application | Fonctionnel |

## Exécution rapide

**Prérequis :** Docker, Docker Compose, Minikube et kubectl.

```bash
git clone https://github.com/hajar-bettiche-07/K8s-Cloud-native-task-manager.git
cd K8s-Cloud-native-task-manager
```

Configurer les variables d'environnement dans un fichier `.env` local (non versionné), puis démarrer les conteneurs :

```bash
docker compose up -d --build
```

Pour Kubernetes :

```bash
minikube start --driver=docker
docker build -t task-manager-flask:1.0 .
minikube image load task-manager-flask:1.0
```

Après avoir configuré les Kubernetes Secrets requis par les manifests :

```bash
kubectl apply -f k8s/
kubectl port-forward svc/flask-service 5001:5000
```

Application accessible sur **http://localhost:5001**.

> Les identifiants et secrets doivent être générés localement et ne doivent jamais être publiés dans le dépôt.

## Limites

Ce projet utilise un cluster Minikube local à nœud unique. Il démontre l'auto-réparation des Pods, mais pas la haute disponibilité multi-nœuds.

## Auteur

**Hajar Bettiche**  
Élève ingénieure en Cloud Computing & Virtualisation  
Université Internationale de Rabat (UIR)
