# DevOps Assignments — Submission Workspace

This workspace contains a runnable demo application and prepared implementation files for the practical assignments visible in the supplied DevSecOps, Helm and IaC lecture materials and Telegram/Google Slides screenshots.

## Included

1. **DevSecOps (10 points):** GitHub Actions workflow with Gitleaks secret scanning, Trivy filesystem scanning and Docker image scanning.
2. **Kubernetes + Helm (20 points):** Helm chart for a FastAPI API with configurable replicas, plus a CloudNativePG cluster manifest configured for one primary and one replica.
3. **OpenTelemetry / Observability:** FastAPI metrics, structured logs, OTLP traces, Prometheus, Grafana, Loki, Alloy and Jaeger via Docker Compose.
4. **Dokku:** deployment guide and helper scripts for app creation, Redis/PostgreSQL provisioning, linking and Git deployment.
5. **IaC starter (not a confirmed practical assignment):** Terraform/Yandex Cloud example aligned with the lecture. The separate `Homework iac.pdf` was not processed because it contains an explicit author opt-out notice.

## Important execution status

The source files and configurations are prepared. They have **not** been deployed or run here: this environment does not have Docker, kubectl, Helm, Multipass or access to your Mac desktop / cloud account. The GitHub repositories you supplied could not be cloned because outbound network access from this environment is unavailable. Do not describe the cloud/Kubernetes/Dokku deployments as completed until you run them and capture the evidence.

## Prerequisites on your Mac

- Git
- Docker Desktop
- `kubectl`
- Helm 3
- A Kubernetes cluster (Minikube or k3s) for the Kubernetes assignment
- A Linux VM with a public IP for Dokku (Multipass locally or a VPS)
- Terraform and a Yandex Cloud account only if you choose to use the IaC starter

## 1. Run the demo and observability stack

```bash
cd app
cp .env.example .env
docker compose up --build -d
```

Check:

- API: http://localhost:8000/
- Health: http://localhost:8000/health
- Prometheus metrics: http://localhost:8000/metrics
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (default local demo credentials: admin / admin)
- Jaeger: http://localhost:16686
- Loki: http://localhost:3100

Generate traffic and a sample background task:

```bash
curl http://localhost:8000/
curl http://localhost:8000/health
curl -X POST http://localhost:8000/tasks -H 'Content-Type: application/json' -d '{"seconds":2}'
```

Then check `GET /tasks/{task_id}` using the returned ID. Grafana's Prometheus and Loki data sources are provisioned automatically. Jaeger receives OTLP traces from the API.

Stop:

```bash
docker compose down
```

## 2. DevSecOps pipeline

Copy this workspace to a GitHub repository (or merge `.github/workflows/devsecops.yml` into an existing repo). Push a commit to `main` or open a pull request. The workflow runs:

- Gitleaks: searches the repository for committed secrets.
- Trivy filesystem scan: scans dependencies and configuration for vulnerabilities/misconfiguration.
- Docker build and Trivy image scan.

The workflow is configured to fail on HIGH/CRITICAL findings. A first run may fail if the scanner finds real issues; inspect the report and fix findings rather than suppressing them blindly.

## 3. Kubernetes + Helm + CNPG

First install the CloudNativePG operator in your Kubernetes cluster using the official installation method for your cluster. Then:

```bash
kubectl create namespace devops-demo --dry-run=client -o yaml | kubectl apply -f -
# Copy secret.example.yaml to secret.yaml, change its password, then apply it:
kubectl apply -f kubernetes/cnpg/secret.yaml
kubectl apply -f kubernetes/cnpg/cluster.yaml
kubectl -n devops-demo get clusters,pods,svc
helm upgrade --install devops-demo ./kubernetes/helm/devops-demo --namespace devops-demo --create-namespace
kubectl -n devops-demo get deployments,pods,svc
```

The CNPG manifest requests one primary and one replica (`instances: 2`). Before applying, copy `kubernetes/cnpg/secret.example.yaml` to `kubernetes/cnpg/secret.yaml`, change the password, and apply that secret. The secret file is intentionally not included in the ZIP. The Helm chart defaults to two API replicas. Update `kubernetes/helm/devops-demo/values.yaml` for image/replica changes. The chart uses a placeholder image name; build and publish the image to a registry accessible by your cluster, then set `image.repository` and `image.tag`.

For a local Minikube cluster, you can build the image inside Minikube's Docker daemon or push it to a registry. CNPG requires a supported Kubernetes cluster and sufficient resources; allow time for the operator and database pods to become ready.

## 4. Dokku

See `dokku/README.md`. Dokku must be installed on a Linux VM, not directly on macOS. The included scripts show the expected commands but require your VM IP, SSH access and a DNS name (or an IP-based test setup). Do not paste private SSH keys or cloud credentials into this folder or Git.

## 5. IaC starter

See `terraform/README.md`. It is an example only, not a confirmed interpretation of the protected `Homework iac.pdf`. It uses the Yandex Cloud provider pattern shown in the lecture. Review the variables and resource settings before running `terraform apply`; applying creates billable cloud resources.

## Evidence to capture for submission

- DevSecOps: GitHub Actions successful run showing the security jobs.
- Helm/Kubernetes: `kubectl get pods`, `kubectl get clusters` and `helm list -n devops-demo`.
- OpenTelemetry: Grafana dashboard with API metrics, Loki logs, Jaeger trace view.
- Dokku: `dokku apps:list`, `dokku ps:report <app>`, and application response in browser/curl.
- IaC (only if assigned): Terraform plan/apply output and cloud console resource view.

## Notes

- This is a prepared implementation workspace, not proof that remote services have been deployed.
- Change all demo passwords before exposing services beyond localhost.
- Never commit `.env`, Terraform state, private keys, cloud tokens or real secrets.
