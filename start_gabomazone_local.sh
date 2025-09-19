#!/bin/bash

# Script de lancement local de Gabomazone (sans Docker)
# Usage: ./start_gabomazone_local.sh

echo "🚀 Démarrage local de Gabomazone (sans Docker)..."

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
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}  GABOMAZONE - LANCEMENT LOCAL${NC}"
    echo -e "${BLUE}========================================${NC}"
}

print_header

# Vérifier Python
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Vérifier Node.js
if ! command -v node &> /dev/null; then
    print_error "Node.js n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Vérifier npm
if ! command -v npm &> /dev/null; then
    print_error "npm n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

print_message "Configuration détectée:"
echo "  Python: $(python3 --version)"
echo "  Node.js: $(node --version)"
echo "  npm: $(npm --version)"

# Démarrer le backend
print_message "Démarrage du backend..."
cd backend

# Vérifier si l'environnement virtuel existe
if [ ! -d "venv" ]; then
    print_message "Création de l'environnement virtuel..."
    python3 -m venv venv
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

# Installer les dépendances
print_message "Installation des dépendances backend..."
pip install -r requirements.txt

# Appliquer les migrations
print_message "Application des migrations..."
python3 manage.py makemigrations
python3 manage.py migrate

# Créer un superutilisateur
print_message "Création du superutilisateur..."
python3 manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@gabomazone.com', 'admin123')
    print('Superutilisateur créé: admin/admin123')
else:
    print('Superutilisateur existe déjà')
EOF

# Collecter les fichiers statiques
print_message "Collecte des fichiers statiques..."
python3 manage.py collectstatic --noinput

# Démarrer le backend en arrière-plan
print_message "Démarrage du serveur backend..."
python3 manage.py runserver 0.0.0.0:8000 &
BACKEND_PID=$!

# Attendre que le backend soit prêt
print_message "Attente du backend..."
sleep 10

# Vérifier que le backend fonctionne
if curl -f http://localhost:8000/api/ >/dev/null 2>&1; then
    print_message "✅ Backend démarré avec succès!"
else
    print_warning "⚠️  Backend en cours de démarrage..."
fi

# Démarrer le frontend
print_message "Démarrage du frontend..."
cd ../frontend

# Installer les dépendances frontend
print_message "Installation des dépendances frontend..."
npm install

# Créer le fichier .env
if [ ! -f ".env" ]; then
    print_message "Création du fichier .env..."
    cat > .env << EOF
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_SOCKET_URL=http://localhost:8000
REACT_APP_APP_NAME=Gabomazone
REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_key_here
REACT_APP_PAYPAL_CLIENT_ID=your_paypal_client_id_here
REACT_APP_AIRTEL_MONEY_CLIENT_ID=your_airtel_money_client_id_here
REACT_APP_ENVIRONMENT=development
REACT_APP_DEBUG=true
EOF
fi

# Démarrer le frontend
print_message "Démarrage du serveur frontend..."
npm start &
FRONTEND_PID=$!

# Attendre que le frontend soit prêt
print_message "Attente du frontend..."
sleep 15

# Afficher les informations de connexion
print_message "🎉 Application démarrée avec succès!"
echo ""
echo -e "${GREEN}🌐 Frontend React:${NC} http://localhost:3000"
echo -e "${GREEN}🔧 Backend API:${NC} http://localhost:8000"
echo -e "${GREEN}📚 Documentation API:${NC} http://localhost:8000/api/docs/"
echo -e "${GREEN}🔧 Interface Admin:${NC} http://localhost:8000/admin/"
echo -e "${GREEN}👤 Superutilisateur:${NC} admin / admin123"
echo ""

# Afficher les commandes utiles
echo -e "${YELLOW}Commandes utiles:${NC}"
echo "  Arrêter l'application: kill $BACKEND_PID $FRONTEND_PID"
echo "  Voir les logs backend: tail -f backend/logs/django.log"
echo "  Voir les logs frontend: tail -f frontend/logs/react.log"
echo ""

# Fonction de nettoyage
cleanup() {
    print_message "Arrêt de l'application..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit 0
}

# Capturer Ctrl+C
trap cleanup SIGINT

print_message "🚀 Gabomazone est maintenant disponible! Ouvrez http://localhost:3000 dans votre navigateur."
print_message "Appuyez sur Ctrl+C pour arrêter l'application."

# Attendre indéfiniment
wait
