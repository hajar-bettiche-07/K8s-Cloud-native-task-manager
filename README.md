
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

The application is deployed on a local Kubernetes cluster using Minikube. Flask runs with three replicas, while PostgreSQL uses persistent storage through a PersistentVolumeClaim.

```mermaid
flowchart TB
    U["User / Browser"]
    PF["Port Forwarding<br/>localhost:5001"]

    subgraph K8S["Kubernetes Cluster - Minikube"]
        FS["Flask Service<br/>ClusterIP : 5000"]

        subgraph FD["Flask Deployment - 3 Replicas"]
            F1["Flask Pod 1"]
            F2["Flask Pod 2"]
            F3["Flask Pod 3"]
        end

        PS["PostgreSQL Service<br/>ClusterIP : 5432"]

        subgraph PD["PostgreSQL Deployment"]
            DB["PostgreSQL Pod"]
        end

        PVC[("PersistentVolumeClaim<br/>1 GiB")]
        PV[("Persistent Storage")]

        FS --> F1
        FS --> F2
        FS --> F3

        F1 --> PS
        F2 --> PS
        F3 --> PS

        PS --> DB
        DB --> PVC
        PVC --> PV
    end

    U --> PF --> FS

    classDef client fill:#EDE9FE,stroke:#7C3AED,color:#312E81
    classDef service fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef pod fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef storage fill:#FEF3C7,stroke:#D97706,color:#78350F

    class U,PF client
    class FS,PS service
    class F1,F2,F3,DB pod
    class PVC,PV storage
```

**Architecture highlights:**
- **Flask Service:** Provides a stable endpoint for the three Flask replicas.
- **Flask Deployment:** Maintains the desired number of Pods and automatically replaces failed instances.
- **PostgreSQL Service:** Enables internal database communication using Kubernetes DNS.
- **PersistentVolumeClaim:** Provides persistent storage for PostgreSQL data.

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
│   │   └── app.py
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

Generate unique credentials locally and save them in a `.env` file in the project root:

```bash
python3 - <<'PYCODE'
from pathlib import Path
import secrets

password = secrets.token_hex(24)
flask_key = secrets.token_hex(32)

Path('.env').write_text(
    f'POSTGRES_PASSWORD={password}\nSECRET_KEY={flask_key}\n'
)

Path('.env').chmod(0o600)
print('Local .env file created with randomly generated credentials.')
PYCODE
```

**Security:** Never commit `.env` or real credentials to Git. Ensure `.env` is listed in `.gitignore`. The generated credentials are for your local environment; do not paste their values into this README.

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

Use the credentials already generated in your local `.env` file.

The following commands create temporary files with restricted permissions, then import them into Kubernetes Secrets without putting the secret values directly in the command arguments.

```bash
python3 - <<'PYCODE'
from pathlib import Path
from urllib.parse import quote

values = dict(
    line.split('=', 1)
    for line in Path('.env').read_text().splitlines()
    if '=' in line
)

password = values['POSTGRES_PASSWORD']
flask_key = values['SECRET_KEY']

secret_dir = Path('.local-k8s-secrets')
secret_dir.mkdir(mode=0o700, exist_ok=True)

for filename, value in {
    'password': password,
    'database-url': f"postgresql+psycopg://taskuser:{quote(password, safe='')}@postgres:5432/taskdb",
    'secret-key': flask_key,
}.items():
    path = secret_dir / filename
    path.write_text(value)
    path.chmod(0o600)
PYCODE
```

Create the PostgreSQL Secret:

```bash
minikube kubectl -- create secret generic postgres-secret \
  --from-file=password=.local-k8s-secrets/password
```

Create the Flask Secret:

```bash
minikube kubectl -- create secret generic flask-secret \
  --from-file=database-url=.local-k8s-secrets/database-url \
  --from-file=secret-key=.local-k8s-secrets/secret-key
```

Remove the temporary credential files:

```bash
rm -rf .local-k8s-secrets
```

**Security notes:**

- Add `.local-k8s-secrets/` to `.gitignore`.
- Never commit actual credentials or Kubernetes Secret values.
- The commands assume that the PostgreSQL user, database, and Secret keys match the Kubernetes manifests (`taskuser`, `taskdb`, `password`, `database-url`, and `secret-key`).
- For production environments, use a dedicated secret management solution.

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

## Author

**Hajar Bettiche**

Cloud Computing & Virtualization Engineering Student

Université Internationale de Rabat (UIR)
