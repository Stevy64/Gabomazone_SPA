#!/bin/bash

# Script d'installation de Docker dans WSL2
# Usage: ./install_docker_wsl2.sh

echo "🐳 Installation de Docker dans WSL2..."

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_message() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}  INSTALLATION DOCKER WSL2${NC}"
    echo -e "${BLUE}================================${NC}"
}

print_header

# Vérifier si nous sommes dans WSL2
if [ ! -f /proc/version ] || ! grep -q Microsoft /proc/version; then
    print_error "Ce script est conçu pour WSL2. Veuillez l'exécuter dans WSL2."
    exit 1
fi

# Mettre à jour le système
print_message "Mise à jour du système..."
sudo apt-get update

# Installer les dépendances
print_message "Installation des dépendances..."
sudo apt-get install -y \
    apt-transport-https \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Ajouter la clé GPG officielle de Docker
print_message "Ajout de la clé GPG Docker..."
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Ajouter le repository Docker
print_message "Ajout du repository Docker..."
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Mettre à jour les packages
print_message "Mise à jour des packages..."
sudo apt-get update

# Installer Docker
print_message "Installation de Docker..."
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Ajouter l'utilisateur au groupe docker
print_message "Ajout de l'utilisateur au groupe docker..."
sudo usermod -aG docker $USER

# Installer Docker Compose standalone
print_message "Installation de Docker Compose..."
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Créer un lien symbolique
sudo ln -sf /usr/local/bin/docker-compose /usr/bin/docker-compose

# Démarrer Docker
print_message "Démarrage de Docker..."
sudo service docker start

# Vérifier l'installation
print_message "Vérification de l'installation..."
if command -v docker &> /dev/null; then
    print_message "✅ Docker installé avec succès!"
    docker --version
else
    print_error "❌ Échec de l'installation de Docker"
    exit 1
fi

if command -v docker-compose &> /dev/null; then
    print_message "✅ Docker Compose installé avec succès!"
    docker-compose --version
else
    print_error "❌ Échec de l'installation de Docker Compose"
    exit 1
fi

print_message "🎉 Installation terminée!"
print_warning "⚠️  Vous devez redémarrer votre session WSL2 pour que les changements prennent effet."
print_warning "⚠️  Ou exécutez: newgrp docker"

echo ""
print_message "Commandes utiles:"
echo "  Vérifier Docker: docker --version"
echo "  Vérifier Docker Compose: docker-compose --version"
echo "  Tester Docker: docker run hello-world"
echo "  Redémarrer WSL2: wsl --shutdown (dans PowerShell Windows)"
