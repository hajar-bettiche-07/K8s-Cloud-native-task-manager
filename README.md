
# Cloud-Native Task Manager
### Containerized CRUD Application with Docker & Kubernetes

A cloud-native task management application developed with **Flask** and **PostgreSQL**, containerized using **Docker**, and deployed on a local **Kubernetes cluster with Minikube**.

The project demonstrates the complete deployment lifecycle of a web application, from local development to container orchestration, with a focus on **persistent storage, horizontal scaling, health monitoring, and self-healing**.

## Project Overview

The main objective is to design and deploy a functional CRUD application using modern containerization and orchestration technologies.

The implementation follows three stages:

1. **Local Development:** Build and validate the Flask application with PostgreSQL.
2. **Containerization:** Package the application into a Docker image and deploy the application stack with Docker Compose.
3. **Kubernetes Orchestration:** Deploy the services on Minikube and validate scaling, persistent storage, and automatic Pod recovery.

## Architecture

The application follows a two-tier architecture:

- **Application Layer:** Flask handles HTTP requests, business logic, and CRUD operations through SQLAlchemy.
- **Database Layer:** PostgreSQL provides persistent storage for task records.

### Kubernetes Architecture

```text
                    User / Browser
                          |
                    localhost:5001
                          |
                    Port Forwarding
                          |
                  +----------------+
                  | Flask Service  |
                  |   ClusterIP    |
                  +----------------+
                          |
                  Flask Deployment
                     3 Replicas
                   /     |     \
              Flask   Flask   Flask
              Pod 1   Pod 2   Pod 3
                   \     |     /
                          |
                PostgreSQL Service
                     ClusterIP
                          |
                PostgreSQL Deployment
                       1 Pod
                          |
                  PersistentVolumeClaim
                         1 GiB
                          |
                   Persistent Storage
```

Kubernetes Services provide stable internal communication between application components. Flask Pods connect to the PostgreSQL Service using Kubernetes DNS.

The PostgreSQL PersistentVolumeClaim ensures that database files are stored outside the container's ephemeral filesystem.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask, SQLAlchemy |
| Frontend | HTML, CSS, JavaScript |
| Database | PostgreSQL 18 |
| Application Server | Gunicorn |
| Containerization | Docker |
| Multi-Container Deployment | Docker Compose |
| Container Orchestration | Kubernetes, Minikube |
| Storage | Docker Volumes, Kubernetes PVC |
| Configuration | Environment Variables, Kubernetes Secrets |
| Development Environment | Ubuntu WSL2, VS Code |
| Version Control | Git, GitHub |

## Key Features

### Application Features

- Create, read, update, and delete tasks.
- Assign task priorities and statuses.
- Filter tasks by status.
- Display task statistics on a dashboard.
- Store task information in PostgreSQL.

### Infrastructure Features

- Docker image built from a custom Dockerfile.
- Flask and PostgreSQL deployed using Docker Compose.
- Persistent PostgreSQL storage using a Docker named volume.
- Kubernetes Deployments and ClusterIP Services.
- Kubernetes Secrets for database connection configuration.
- PostgreSQL PersistentVolumeClaim (1 GiB).
- Readiness and liveness probes for Flask.
- Horizontal scaling from 1 to 3 Flask Pods.
- Automatic Pod replacement through Kubernetes self-healing.

## Project Structure

```text
task-manager/
├── .venv/                     # Local Python environment (ignored)
├── app/
│   ├── __pycache__/           # Python cache (ignored)
│   ├── static/
│   │   ├── script.js
│   │   └── style.css
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   └── task_form.html
│   └── app.py
├── k8s/
│   ├── flask.yaml
│   └── postgres.yaml
├── screenshots/               # Project screenshots (local)
├── .dockerignore
├── .env                       # Local secrets (ignored)
├── .gitignore
├── compose.yaml
├── Dockerfile
├── README.md
└── requirements.txt
```

The `.env` file and Python virtual environment are excluded from version control.

## Getting Started

### Prerequisites

- Docker Desktop with Docker Compose
- Ubuntu WSL2 or a compatible Linux environment
- Git
- Minikube
- kubectl (or `minikube kubectl`)

### Clone the Repository

```bash
git clone https://github.com/hajar-bettiche-07/K8s-Cloud-native-task-manager.git
cd K8s-Cloud-native-task-manager
```

### Configure Environment Variables

Create a `.env` file in the project root:

```dotenv
POSTGRES_PASSWORD=taskpass
SECRET_KEY=replace-with-a-random-secret
```

Generate a random Flask secret key using:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Replace the sample `SECRET_KEY` value with the generated key.

The password shown above is for local demonstration only.

## Deployment with Docker Compose

### Build and Start the Application

```bash
docker compose up -d --build
```

This command builds the Flask image and starts two services:

- `db`: PostgreSQL database with persistent storage.
- `web`: Flask application served by Gunicorn.

The Flask container starts after the PostgreSQL health check succeeds.

### Verify Containers

```bash
docker compose ps
```

### Access the Application

Open:

**http://localhost:5000**

### Stop the Application

```bash
docker compose down
```

The named PostgreSQL volume is preserved.

To remove the containers and their associated named volumes:

```bash
docker compose down -v
```

**Warning:** The `-v` option deletes the database volume and its stored data.

## Kubernetes Deployment

### 1. Start Minikube

```bash
minikube start --driver=docker --cpus=2 --memory=3072
```

Verify the cluster:

```bash
minikube kubectl -- get nodes
```

### 2. Build and Load the Docker Image

```bash
docker build -t task-manager-flask:1.0 .
minikube image load task-manager-flask:1.0
```

The image is loaded into Minikube so that Kubernetes can use it without pulling it from a public container registry.

### 3. Create Kubernetes Secrets

Create the PostgreSQL Secret:

```bash
minikube kubectl -- create secret generic postgres-secret \
  --from-literal=password=taskpass
```

Create the Flask Secret:

```bash
minikube kubectl -- create secret generic flask-secret \
  --from-literal=database-url='postgresql+psycopg://taskuser:taskpass@postgres:5432/taskdb' \
  --from-literal=secret-key='replace-with-a-random-secret'
```

These are example credentials for a local lab environment. Use secure credentials and appropriate secret management for real deployments.

### 4. Deploy PostgreSQL

```bash
minikube kubectl -- apply -f k8s/postgres.yaml
```

Verify the persistent storage:

```bash
minikube kubectl -- get pvc
```

Expected PVC status:

```text
postgres-pvc   Bound
```

### 5. Deploy Flask

```bash
minikube kubectl -- apply -f k8s/flask.yaml
```

Wait for the rollout:

```bash
minikube kubectl -- rollout status deployment/flask
```

Check the Pods:

```bash
minikube kubectl -- get pods
```

The final Kubernetes configuration runs three Flask replicas and one PostgreSQL replica.

### 6. Access the Application

```bash
minikube kubectl -- port-forward svc/flask-service 5001:5000
```

Open:

**http://localhost:5001**

Keep the port-forward terminal running while accessing the application.

## Testing and Validation

### CRUD Operations

The application was validated using the following operations:

| Operation | Validation |
|---|---|
| Create | Add a task through the web form |
| Read | Display tasks and dashboard statistics |
| Update | Modify an existing task's status |
| Delete | Delete a task after confirmation |

CRUD operations were tested locally and through the Kubernetes deployment.

### Docker Volume Persistence

The following sequence was executed:

```bash
docker compose down
docker compose up -d
```

A previously created task remained available after the containers were recreated.

**Result:** PostgreSQL data persisted through the Docker named volume.

### Horizontal Scaling

The Flask Deployment was scaled to three replicas:

```bash
minikube kubectl -- scale deployment/flask --replicas=3
```

Verification:

```bash
minikube kubectl -- get pods
```

**Observed result:** Three Flask Pods reached `1/1 Running`, alongside one PostgreSQL Pod.

### Kubernetes Self-Healing

One Flask Pod was manually deleted:

```bash
minikube kubectl -- get pods
minikube kubectl -- delete pod <flask-pod-name>
```

The cluster state was checked again:

```bash
minikube kubectl -- get pods
```

**Observed result:** Kubernetes automatically created a replacement Flask Pod to maintain the desired replica count.

After the replacement, the application remained accessible and the previously created task was still present.

### Health Checks and Logs

The Flask Deployment uses HTTP readiness and liveness probes on `/health`.

Verify the Deployment:

```bash
minikube kubectl -- rollout status deployment/flask
```

Inspect application logs:

```bash
minikube kubectl -- logs deployment/flask --tail=20
```

The observed logs confirmed that Gunicorn started successfully and initialized its workers.

## Project Results

| Test | Result |
|---|---|
| Flask CRUD functionality | Passed |
| Docker image build | Passed |
| Docker Compose deployment | Passed |
| Docker volume persistence | Passed |
| Minikube cluster initialization | Passed |
| Kubernetes Flask and PostgreSQL deployment | Passed |
| PostgreSQL PVC binding | Passed |
| CRUD access through Kubernetes | Passed |
| Horizontal scaling to 3 Flask Pods | Passed |
| Automatic Pod replacement | Passed |
| Application access after Pod replacement | Passed |
| Gunicorn startup logs | Passed |

## Limitations and Future Improvements

This project was implemented in a local, single-node Minikube environment.

Potential improvements include:

- Deploying on a multi-node Kubernetes cluster.
- Introducing PostgreSQL replication and automated failover.
- Using Kubernetes Ingress with HTTPS.
- Automating image builds and deployments through CI/CD.
- Implementing centralized logging and observability.
- Using a production-grade secret management solution.

The current implementation demonstrates Pod-level self-healing but does not provide multi-node high availability or database failover.

## Repository

**GitHub:** https://github.com/hajar-bettiche-07/K8s-Cloud-native-task-manager

## Author

**Hajar Bettiche**

Cloud Computing & Virtualization Engineering Student

Université Internationale de Rabat (UIR)
