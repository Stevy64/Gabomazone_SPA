#!/bin/bash

# Script de lancement automatisé pour le frontend Gabomazone
# Usage: ./start_frontend.sh

echo "🚀 Démarrage du frontend Gabomazone..."

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction pour afficher les messages colorés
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
    echo -e "${BLUE}  GABOMAZONE FRONTEND STARTUP${NC}"
    echo -e "${BLUE}================================${NC}"
}

# Afficher l'en-tête
print_header

# Vérifier si Node.js est installé
if ! command -v node &> /dev/null; then
    print_error "Node.js n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Vérifier si npm est installé
if ! command -v npm &> /dev/null; then
    print_error "npm n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Vérifier si nous sommes dans le bon répertoire
if [ ! -f "package.json" ]; then
    print_error "package.json non trouvé. Assurez-vous d'être dans le répertoire frontend/"
    exit 1
fi

# Vérifier la version de Node.js
NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 16 ]; then
    print_warning "Node.js version $NODE_VERSION détectée. Version 16+ recommandée."
fi

# Vérifier si node_modules existe
if [ ! -d "node_modules" ]; then
    print_message "Installation des dépendances npm..."
    npm install
    
    if [ $? -ne 0 ]; then
        print_error "Échec de l'installation des dépendances npm"
        exit 1
    fi
else
    print_message "Vérification des dépendances..."
    npm audit fix --force
fi

# Vérifier les vulnérabilités
print_message "Vérification des vulnérabilités de sécurité..."
npm audit

# Créer le fichier .env s'il n'existe pas
if [ ! -f ".env" ]; then
    print_message "Création du fichier .env..."
    cat > .env << EOF
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_APP_NAME=Gabomazone
REACT_APP_SOCKET_URL=http://localhost:8000
REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable_key_here
REACT_APP_PAYPAL_CLIENT_ID=your_paypal_client_id_here
REACT_APP_AIRTEL_MONEY_CLIENT_ID=your_airtel_money_client_id_here
REACT_APP_ENVIRONMENT=development
REACT_APP_DEBUG=true
EOF
    print_warning "Fichier .env créé avec des valeurs par défaut. Veuillez les configurer."
fi

# Vérifier la configuration
print_message "Vérification de la configuration..."
if ! grep -q "REACT_APP_API_URL" .env; then
    print_warning "REACT_APP_API_URL non trouvé dans .env"
fi

# Afficher les informations de connexion
print_message "Configuration terminée avec succès!"
echo ""
echo -e "${GREEN}🌐 Frontend disponible sur:${NC} http://localhost:3000"
echo -e "${GREEN}🔧 Mode développement:${NC} Activé"
echo -e "${GREEN}📱 Mobile responsive:${NC} Activé"
echo ""

# Démarrer le serveur de développement React
print_message "Démarrage du serveur de développement React..."
echo -e "${YELLOW}Appuyez sur Ctrl+C pour arrêter le serveur${NC}"
echo ""

npm start
