#!/bin/bash

# Script de lancement complet de l'application Gabomazone avec Docker
# Usage: ./start_gabomazone.sh

echo "🚀 Démarrage complet de Gabomazone avec Docker..."

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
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
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}  GABOMAZONE - E-COMMERCE MULTIVENDEUR${NC}"
    echo -e "${BLUE}========================================${NC}"
}

# Afficher l'en-tête
print_header

# Vérifier si Docker est installé
if ! command -v docker &> /dev/null; then
    print_error "Docker n'est pas installé. Veuillez l'installer d'abord."
    echo "Installation: https://docs.docker.com/get-docker/"
    exit 1
fi

# Vérifier si Docker Compose est installé
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose n'est pas installé. Veuillez l'installer d'abord."
    echo "Installation: https://docs.docker.com/compose/install/"
    exit 1
fi

# Vérifier si nous sommes dans le bon répertoire
if [ ! -f "docker-compose.yml" ]; then
    print_error "docker-compose.yml non trouvé. Assurez-vous d'être dans le répertoire racine du projet."
    exit 1
fi

# Arrêter les conteneurs existants
print_message "Arrêt des conteneurs existants..."
docker-compose down 2>/dev/null || true

# Nettoyer les images orphelines
print_message "Nettoyage des images Docker..."
docker system prune -f

# Construire toutes les images
print_message "Construction des images Docker..."
docker-compose build --no-cache

if [ $? -ne 0 ]; then
    print_error "Échec de la construction des images Docker"
    exit 1
fi

# Démarrer les services dans l'ordre
print_message "Démarrage de la base de données..."
docker-compose up -d db redis

# Attendre que la base de données soit prête
print_message "Attente de la base de données..."
sleep 15

print_message "Démarrage du backend..."
docker-compose up -d backend

# Attendre que le backend soit prêt
print_message "Attente du backend..."
sleep 20

print_message "Démarrage du frontend..."
docker-compose up -d frontend

# Attendre que le frontend soit prêt
print_message "Attente du frontend..."
sleep 15

print_message "Démarrage du reverse proxy Nginx..."
docker-compose up -d nginx

# Attendre que tous les services soient prêts
print_message "Attente de tous les services..."
sleep 10

# Vérifier le statut des services
print_message "Vérification du statut des services..."
docker-compose ps

# Afficher les logs des services
print_message "Logs des services:"
echo -e "${PURPLE}=== BACKEND LOGS ===${NC}"
docker-compose logs --tail=10 backend

echo -e "${PURPLE}=== FRONTEND LOGS ===${NC}"
docker-compose logs --tail=10 frontend

echo -e "${PURPLE}=== NGINX LOGS ===${NC}"
docker-compose logs --tail=5 nginx

# Afficher les informations de connexion
print_message "🎉 Application démarrée avec succès!"
echo ""
echo -e "${GREEN}🌐 Application principale:${NC} http://localhost"
echo -e "${GREEN}📱 Frontend React:${NC} http://localhost:3000"
echo -e "${GREEN}🔧 Backend API:${NC} http://localhost:8000"
echo -e "${GREEN}📚 Documentation API:${NC} http://localhost:8000/api/docs/"
echo -e "${GREEN}🔧 Interface Admin:${NC} http://localhost:8000/admin/"
echo -e "${GREEN}👤 Superutilisateur:${NC} admin / admin123"
echo ""
echo -e "${GREEN}🗄️  Base de données:${NC} PostgreSQL sur le port 5432"
echo -e "${GREEN}📦 Cache Redis:${NC} Redis sur le port 6379"
echo -e "${GREEN}🌐 Reverse Proxy:${NC} Nginx sur le port 80"
echo ""

# Afficher les commandes utiles
echo -e "${YELLOW}Commandes utiles:${NC}"
echo "  Voir tous les logs: docker-compose logs -f"
echo "  Voir les logs backend: docker-compose logs -f backend"
echo "  Voir les logs frontend: docker-compose logs -f frontend"
echo "  Arrêter l'application: docker-compose down"
echo "  Redémarrer un service: docker-compose restart [service]"
echo "  Accéder au shell backend: docker-compose exec backend bash"
echo "  Accéder au shell frontend: docker-compose exec frontend sh"
echo "  Voir l'utilisation des ressources: docker stats"
echo ""

# Vérifier la santé des services
print_message "Vérification de la santé des services..."
sleep 5

# Test de l'API
if curl -f http://localhost:8000/api/ >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend API: OK${NC}"
else
    echo -e "${RED}❌ Backend API: ERREUR${NC}"
fi

# Test du frontend
if curl -f http://localhost:3000 >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend React: OK${NC}"
else
    echo -e "${RED}❌ Frontend React: ERREUR${NC}"
fi

# Test de Nginx
if curl -f http://localhost >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Reverse Proxy Nginx: OK${NC}"
else
    echo -e "${RED}❌ Reverse Proxy Nginx: ERREUR${NC}"
fi

echo ""
print_message "🚀 Gabomazone est maintenant disponible! Ouvrez http://localhost dans votre navigateur."

