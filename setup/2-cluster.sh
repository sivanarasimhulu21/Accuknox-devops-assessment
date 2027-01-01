#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
minikube start --driver=docker
minikube addons enable traefik
kubectl wait -n kube-system --for=condition=Available deployment -l app.kubernetes.io/name=traefik --timeout=300s

mkdir -p tls
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout tls/wisecow.key -out tls/wisecow.crt \
  -subj "/CN=wisecow.local" -addext "subjectAltName=DNS:wisecow.local"

grep -q "wisecow.local" /etc/hosts || echo "127.0.0.1 wisecow.local" | sudo tee -a /etc/hosts >/dev/null

kubectl apply -f k8s/namespace.yaml
kubectl create secret tls wisecow-tls -n wisecow \
  --cert=tls/wisecow.crt --key=tls/wisecow.key \
  --dry-run=client -o yaml | kubectl apply -f -
echo "Cluster and TLS secret are ready."
