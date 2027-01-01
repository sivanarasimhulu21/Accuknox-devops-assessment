# Wisecow DevOps Assessment

A containerized deployment of the **Wisecow** application using Docker
and Kubernetes, with a GitHub Actions CI/CD workflow. This repository
also includes two Python automation scripts: a system health monitor and
an HTTP application health checker.

## Project overview

The assessment implementation covers:

-   Docker image build for the Wisecow application.
-   Kubernetes Deployment and Service in the `wisecow` namespace.
-   NGINX Ingress for HTTP/HTTPS routing.
-   TLS configuration for local HTTPS testing using a locally generated
    certificate.
-   GitHub Actions workflow to build and push the container image to
    GitHub Container Registry (GHCR), then deploy it to the Kubernetes
    cluster through a self-hosted runner.
-   Python scripts for system monitoring and application availability
    checks.

## Architecture

``` text
GitHub repository
       |
       | push to main
       v
GitHub Actions
       |
       +---- Build Docker image
       |
       +---- Push image to GHCR
       |
       v
Self-hosted GitHub Actions runner
       |
       v
Kubernetes (Minikube)
       |
       +---- Wisecow Deployment (2 replicas)
       |
       +---- ClusterIP Service
       |
       +---- NGINX Ingress
                  |
                  +---- HTTPS / TLS
```

## Repository structure

``` text
.
├── .github/
│   └── workflows/
│       └── ci-cd.yaml
├── k8s/
│   ├── deployment.yaml
│   ├── ingress.yaml
│   ├── namespace.yaml
│   └── service.yaml
├── scripts/
│   ├── app_health.py
│   └── system_health.py
├── setup/
│   ├── 1-install.sh
│   └── 2-cluster.sh
├── screenshots/
├── Dockerfile
├── requirements.txt
├── wisecow.sh
└── README.md
```

## Prerequisites

-   Docker Desktop
-   Minikube
-   kubectl
-   Git
-   Python 3
-   A GitHub repository and GitHub Actions enabled

The deployment used for this assessment was tested locally with Minikube
on Windows.

## Run the application locally

Start Docker Desktop, then start the Minikube cluster:

``` powershell
minikube start --driver=docker
minikube addons enable ingress
```

Apply the Kubernetes namespace and application resources:

``` powershell
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
```

Check the deployment:

``` powershell
kubectl get pods -n wisecow
kubectl get svc -n wisecow
kubectl get ingress -n wisecow
kubectl rollout status deployment/wisecow -n wisecow
```

The deployment was verified with two Wisecow pods in the `Running` state
and an NGINX Ingress resource.

## Local hostname and HTTPS testing

For local testing, map `wisecow.local` to the Windows loopback address
in the hosts file:

``` text
C:\Windows\System32\drivers\etc\hosts
```

Add:

``` text
127.0.0.1 wisecow.local
```

Flush the DNS cache:

``` powershell
ipconfig /flushdns
```

Create the Kubernetes TLS secret from your locally generated certificate
and private key (keep both files out of Git):

``` powershell
kubectl create secret tls wisecow-tls `
  --cert=tls\wisecow.crt `
  --key=tls\wisecow.key `
  -n wisecow
```

If the secret already exists, update it with:

``` powershell
kubectl create secret tls wisecow-tls `
  --cert=tls\wisecow.crt `
  --key=tls\wisecow.key `
  -n wisecow `
  --dry-run=client -o yaml | kubectl apply -f -
```

Forward the NGINX Ingress controller HTTPS port to local port `8443`:

``` powershell
kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller 8443:443
```

Keep that terminal open. In a second terminal, test the application:

``` powershell
curl.exe -i --ssl-no-revoke --cacert tls\wisecow.crt https://wisecow.local:8443
```

The local HTTPS endpoint was verified to return **HTTP 200**. The
certificate is for local assessment testing; it is not a publicly
trusted production certificate.

## CI/CD workflow

Workflow file: `.github/workflows/ci-cd.yaml`

The workflow is triggered by a push to the `main` branch and has two
jobs:

1.  **Build**
    -   Checks out the repository.
    -   Authenticates to GitHub Container Registry (GHCR).
    -   Builds the Docker image.
    -   Pushes the image to GHCR using the commit SHA as the image tag.
2.  **Deploy**
    -   Runs on the configured self-hosted Windows runner labelled
        `wisecow`.
    -   Checks out the repository.
    -   Applies the Kubernetes namespace, Service and Ingress manifests.
    -   Updates the Deployment manifest with the image produced by the
        build job.
    -   Applies the Deployment and waits for the rollout to complete.

The successful GitHub Actions run completed both the `build` and
`deploy` jobs.

## Python automation scripts

Install the dependencies:

``` powershell
python -m pip install -r requirements.txt
```

### 1. System health monitor

Run:

``` powershell
python scripts\system_health.py
```

The script reports system health information such as CPU usage, memory
usage, disk usage and process information. It logs health information
and reports threshold alerts when resource usage exceeds the configured
limits.

### 2. Application health checker

Check an HTTP or HTTPS endpoint:

``` powershell
python scripts\app_health.py https://wisecow.local:8443 --cacert tls\wisecow.crt
```

The checker sends HTTP requests, retries failed checks, reports the HTTP
response status and response time, and supports a CA certificate path
for HTTPS verification.

Example successful result:

``` text
INFO UP https://wisecow.local:8443 - HTTP 200
```

## Useful Kubernetes commands

``` powershell
kubectl get pods,svc,ingress -n wisecow
kubectl describe deployment wisecow -n wisecow
kubectl logs deployment/wisecow -n wisecow
kubectl rollout status deployment/wisecow -n wisecow
kubectl rollout restart deployment/wisecow -n wisecow
```

## Security notes

-   Do not commit TLS private keys, runner registration tokens or other
    secrets.
-   The local TLS certificate is intended for local testing only.
-   GitHub Actions uses the repository-provided `GITHUB_TOKEN` to
    authenticate to GHCR.
-   Keep the self-hosted runner online when the deployment job needs to
    execute.

## Assessment evidence

The `screenshots/` directory can contain evidence of:

-   The running Wisecow application.
-   Successful HTTPS response.
-   Kubernetes pods, Service and Ingress.
-   Successful GitHub Actions build and deploy jobs.
-   Python system health and application health-check output.

## Repository

GitHub: https://github.com/sivanarasimhulu21/Accuknox-devops-assessment
