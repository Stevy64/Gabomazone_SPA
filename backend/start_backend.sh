#!/bin/bash

# Script de lancement automatisé pour le backend Gabomazone
# Usage: ./start_backend.sh

echo "🚀 Démarrage du backend Gabomazone..."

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
    echo -e "${BLUE}  GABOMAZONE BACKEND STARTUP${NC}"
    echo -e "${BLUE}================================${NC}"
}

# Afficher l'en-tête
print_header

# Vérifier si Python est installé
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Vérifier si pip est installé
if ! command -v pip3 &> /dev/null; then
    print_error "pip3 n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Vérifier si nous sommes dans le bon répertoire
if [ ! -f "manage.py" ]; then
    print_error "manage.py non trouvé. Assurez-vous d'être dans le répertoire backend/"
    exit 1
fi

# Créer un environnement virtuel s'il n'existe pas
if [ ! -d "venv" ]; then
    print_message "Création de l'environnement virtuel..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        print_error "Échec de la création de l'environnement virtuel"
        exit 1
    fi
fi

# Activer l'environnement virtuel
print_message "Activation de l'environnement virtuel..."
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
elif [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
else
    print_warning "Environnement virtuel non trouvé, utilisation de l'installation système"
fi

# Mettre à jour pip
print_message "Mise à jour de pip..."
pip install --upgrade pip

# Installer les dépendances
print_message "Installation des dépendances..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    print_error "Échec de l'installation des dépendances"
    exit 1
fi

# Vérifier si la base de données existe
if [ ! -f "db.sqlite3" ]; then
    print_message "Création de la base de données..."
    python manage.py makemigrations
    python manage.py migrate
    
    # Créer un superutilisateur par défaut
    print_message "Création d'un superutilisateur par défaut..."
    echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@gabomazone.com', 'admin123') if not User.objects.filter(username='admin').exists() else None" | python manage.py shell
fi

# Collecter les fichiers statiques
print_message "Collecte des fichiers statiques..."
python manage.py collectstatic --noinput

# Vérifier la configuration
print_message "Vérification de la configuration..."
python manage.py check

if [ $? -ne 0 ]; then
    print_error "Erreur de configuration détectée"
    exit 1
fi

# Afficher les informations de connexion
print_message "Configuration terminée avec succès!"
echo ""
echo -e "${GREEN}🌐 Backend disponible sur:${NC} http://localhost:8000"
echo -e "${GREEN}📚 Documentation API:${NC} http://localhost:8000/api/docs/"
echo -e "${GREEN}🔧 Interface Admin:${NC} http://localhost:8000/admin/"
echo -e "${GREEN}👤 Superutilisateur:${NC} admin / admin123"
echo ""

# Démarrer le serveur Django
print_message "Démarrage du serveur Django..."
echo -e "${YELLOW}Appuyez sur Ctrl+C pour arrêter le serveur${NC}"
echo ""

python manage.py runserver 0.0.0.0:8000
