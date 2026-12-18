#!/usr/bin/env bash
# Instala o Docker Engine no Ubuntu pelo repositório oficial.
# Fonte: https://docs.docker.com/engine/install/ubuntu/
# Vai pedir a sua senha do Linux. Pode rodar de novo sem problema.
set -euo pipefail

sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

sudo tee /etc/apt/sources.list.d/docker.sources > /dev/null <<FONTE
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
FONTE

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo docker run --rm hello-world

# Usar o docker sem sudo. Atenção: o grupo docker equivale a acesso de administrador no Linux.
sudo usermod -aG docker "$USER"
echo "PRONTO: Docker instalado. Feche este terminal e abra outro."
