# Wisecow on Kubernetes: AccuKnox DevOps Trainee Assessment

A Bash web server (`fortune` + `cowsay` + `netcat`, port 4499) containerised, deployed to
Minikube, served over TLS and delivered by GitHub Actions.

    push to main -> GitHub-hosted runner: build image, push to GHCR
                 -> self-hosted runner: deploy to Minikube
    HTTPS client -> NGINX Ingress (TLS) -> Service :80 -> 2 Pods :4499

## Layout
| Path | Purpose |
|---|---|
| `Dockerfile` | Non-root container image |
| `k8s/` | Namespace, Deployment, Service, TLS Ingress |
| `.github/workflows/ci-cd.yaml` | Build, push, deploy |
| `setup/` | Tool installation, cluster and TLS secret |
| `scripts/` | Problem Statement 2: system and application health |

## Run it (Ubuntu)
    ./setup/1-install.sh && newgrp docker
    ./setup/2-cluster.sh

Register a self-hosted runner with the label `wisecow`, then push to `main`.
Ubuntu's fortune and cowsay live in `/usr/games`, which the Dockerfile adds to `PATH`.

## Verify TLS
    kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller 8443:443
    curl --cacert tls/wisecow.crt https://wisecow.local:8443

The certificate is self-signed (local environment). Its private key is not committed.
ingress-nginx is retired; it is used here only for a local demo.

## Health scripts
    python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
    python scripts/system_health.py
    python scripts/app_health.py https://wisecow.local:8443 --cacert tls/wisecow.crt

## Security note
The self-hosted runner runs only on pushes to `main`. It is removed after evaluation
because the repository is public.

## Evidence
See `screenshots/`.

