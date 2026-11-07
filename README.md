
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
