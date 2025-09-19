#!/bin/bash

# Script de lancement automatisé pour le frontend Gabomazone avec Docker
# Usage: ./start_frontend_docker.sh

echo "🐳 Démarrage du frontend Gabomazone avec Docker..."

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
    echo -e "${BLUE}  GABOMAZONE FRONTEND DOCKER${NC}"
    echo -e "${BLUE}================================${NC}"
}

# Afficher l'en-tête
print_header

# Vérifier si Docker est installé
if ! command -v docker &> /dev/null; then
    print_error "Docker n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Vérifier si Docker Compose est installé
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Vérifier si nous sommes dans le bon répertoire
if [ ! -f "Dockerfile" ]; then
    print_error "Dockerfile non trouvé. Assurez-vous d'être dans le répertoire frontend/"
    exit 1
fi

# Vérifier que le backend est en cours d'exécution
print_message "Vérification du backend..."
if ! docker-compose ps backend | grep -q "Up"; then
    print_warning "Backend non détecté. Démarrage du backend d'abord..."
    cd ../backend
    ./start_backend_docker.sh
    cd ../frontend
fi

# Construire l'image Docker
print_message "Construction de l'image Docker..."
docker build -t gabomazone-frontend .

if [ $? -ne 0 ]; then
    print_error "Échec de la construction de l'image Docker"
    exit 1
fi

# Démarrer le frontend
print_message "Démarrage du frontend..."
docker-compose up -d frontend

# Attendre que le frontend soit prêt
print_message "Attente du frontend..."
sleep 10

# Vérifier le statut des services
print_message "Vérification du statut des services..."
docker-compose ps

# Afficher les logs du frontend
print_message "Logs du frontend:"
docker-compose logs frontend

# Afficher les informations de connexion
print_message "Configuration terminée avec succès!"
echo ""
echo -e "${GREEN}🌐 Frontend disponible sur:${NC} http://localhost:3000"
echo -e "${GREEN}🔧 Mode développement:${NC} Activé"
echo -e "${GREEN}📱 Mobile responsive:${NC} Activé"
echo -e "${GREEN}🔗 API Backend:${NC} http://localhost:8000/api"
echo ""

# Afficher les commandes utiles
echo -e "${YELLOW}Commandes utiles:${NC}"
echo "  Voir les logs: docker-compose logs -f frontend"
echo "  Arrêter: docker-compose down"
echo "  Redémarrer: docker-compose restart frontend"
echo "  Accéder au shell: docker-compose exec frontend sh"
echo ""

print_message "Frontend démarré avec succès! 🚀"

