#!/usr/bin/env bash
set -euo pipefail
sudo apt-get update
sudo apt-get install -y docker.io git gh curl openssl unzip python3-venv
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"

tmp=$(mktemp -d)
ver=$(curl -fsSL https://dl.k8s.io/release/stable.txt)
curl -fsSLo "$tmp/kubectl" "https://dl.k8s.io/release/$ver/bin/linux/amd64/kubectl"
curl -fsSLo "$tmp/minikube" https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install "$tmp/kubectl" "$tmp/minikube" -t /usr/local/bin/
echo "Done. Now run: newgrp docker"
