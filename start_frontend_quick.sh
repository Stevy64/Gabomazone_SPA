#!/bin/bash

# Script de démarrage rapide du frontend
# Usage: ./start_frontend_quick.sh

echo "🚀 Démarrage rapide du frontend Gabomazone..."

# Couleurs pour les messages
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

print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}  DÉMARRAGE FRONTEND RAPIDE${NC}"
    echo -e "${BLUE}================================${NC}"
}

print_header

# Vérifier si nous sommes dans le bon répertoire
if [ ! -f "frontend/package.json" ]; then
    print_warning "package.json non trouvé. Assurez-vous d'être dans le répertoire racine du projet."
    exit 1
fi

cd frontend

# Vérifier la version de Node.js
NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
print_message "Version de Node.js détectée: $NODE_VERSION"

if [ "$NODE_VERSION" -lt 14 ]; then
    print_warning "Node.js version $NODE_VERSION détectée. Mode développement avec limitations."
fi

# Démarrer l'application en mode développement
print_message "Démarrage de l'application en mode développement..."
print_message "L'application sera disponible sur http://localhost:3000"
print_message "Appuyez sur Ctrl+C pour arrêter"

# Démarrer avec des variables d'environnement pour éviter les erreurs
GENERATE_SOURCEMAP=false npm start
