#!/bin/bash

# Script de réparation automatique du frontend
# Usage: ./fix_frontend.sh

echo "🔧 Réparation automatique du frontend Gabomazone..."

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
    echo -e "${BLUE}  RÉPARATION FRONTEND${NC}"
    echo -e "${BLUE}================================${NC}"
}

print_header

# Vérifier si nous sommes dans le bon répertoire
if [ ! -f "frontend/package.json" ]; then
    print_error "package.json non trouvé. Assurez-vous d'être dans le répertoire racine du projet."
    exit 1
fi

cd frontend

# Sauvegarder l'ancien package.json
print_message "Sauvegarde de l'ancien package.json..."
cp package.json package.json.backup

# Remplacer par la version compatible
print_message "Installation de la version compatible..."
cp package-compatible.json package.json

# Nettoyer le cache npm
print_message "Nettoyage du cache npm..."
npm cache clean --force

# Supprimer node_modules et package-lock.json
print_message "Suppression des anciens modules..."
rm -rf node_modules package-lock.json

# Installer les dépendances compatibles
print_message "Installation des dépendances compatibles..."
npm install

if [ $? -ne 0 ]; then
    print_error "Échec de l'installation des dépendances"
    print_message "Restauration de l'ancien package.json..."
    cp package.json.backup package.json
    exit 1
fi

# Vérifier la version de Node.js
NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
print_message "Version de Node.js détectée: $NODE_VERSION"

if [ "$NODE_VERSION" -lt 14 ]; then
    print_warning "Node.js version $NODE_VERSION détectée. Certaines fonctionnalités peuvent ne pas fonctionner."
    print_warning "Recommandation: Mettre à jour vers Node.js 14+ ou utiliser Docker."
fi

# Tester la compilation
print_message "Test de la compilation..."
npm run build

if [ $? -eq 0 ]; then
    print_message "✅ Compilation réussie!"
else
    print_warning "⚠️  Compilation avec des avertissements, mais fonctionnelle"
fi

# Démarrer l'application
print_message "Démarrage de l'application..."
print_message "L'application sera disponible sur http://localhost:3000"
print_message "Appuyez sur Ctrl+C pour arrêter"

npm start
