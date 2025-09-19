#!/bin/bash

# Script de lancement automatisé pour le backend Gabomazone avec Docker
# Usage: ./start_backend_docker.sh

echo "🐳 Démarrage du backend Gabomazone avec Docker..."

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
    echo -e "${BLUE}  GABOMAZONE BACKEND DOCKER${NC}"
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
    print_error "Dockerfile non trouvé. Assurez-vous d'être dans le répertoire backend/"
    exit 1
fi

# Arrêter les conteneurs existants
print_message "Arrêt des conteneurs existants..."
docker-compose down 2>/dev/null || true

# Construire l'image Docker
print_message "Construction de l'image Docker..."
docker build -t gabomazone-backend .

if [ $? -ne 0 ]; then
    print_error "Échec de la construction de l'image Docker"
    exit 1
fi

# Démarrer les services avec Docker Compose
print_message "Démarrage des services avec Docker Compose..."
docker-compose up -d db redis

# Attendre que la base de données soit prête
print_message "Attente de la base de données..."
sleep 10

# Démarrer le backend
print_message "Démarrage du backend..."
docker-compose up -d backend

# Attendre que le backend soit prêt
print_message "Attente du backend..."
sleep 15

# Vérifier le statut des services
print_message "Vérification du statut des services..."
docker-compose ps

# Afficher les logs du backend
print_message "Logs du backend:"
docker-compose logs backend

# Afficher les informations de connexion
print_message "Configuration terminée avec succès!"
echo ""
echo -e "${GREEN}🌐 Backend disponible sur:${NC} http://localhost:8000"
echo -e "${GREEN}📚 Documentation API:${NC} http://localhost:8000/api/docs/"
echo -e "${GREEN}🔧 Interface Admin:${NC} http://localhost:8000/admin/"
echo -e "${GREEN}👤 Superutilisateur:${NC} admin / admin123"
echo -e "${GREEN}🗄️  Base de données:${NC} PostgreSQL sur le port 5432"
echo -e "${GREEN}📦 Cache Redis:${NC} Redis sur le port 6379"
echo ""

# Afficher les commandes utiles
echo -e "${YELLOW}Commandes utiles:${NC}"
echo "  Voir les logs: docker-compose logs -f backend"
echo "  Arrêter: docker-compose down"
echo "  Redémarrer: docker-compose restart backend"
echo "  Accéder au shell: docker-compose exec backend bash"
echo ""

print_message "Backend démarré avec succès! 🚀"

