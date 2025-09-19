#!/bin/bash

# Script pour pousser le code sur GitHub
# Usage: ./push_to_github.sh

echo "🚀 Push du code Gabomazone sur GitHub..."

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
    echo -e "${BLUE}  PUSH VERS GITHUB${NC}"
    echo -e "${BLUE}================================${NC}"
}

print_header

# Vérifier si nous sommes dans un repository Git
if [ ! -d ".git" ]; then
    print_warning "Ce n'est pas un repository Git. Initialisation..."
    git init
fi

# Vérifier le statut
print_message "Vérification du statut Git..."
git status

# Demander l'URL du repository
echo ""
print_message "Entrez l'URL de votre repository GitHub :"
print_warning "Exemple: https://github.com/votre-username/Gabomazone_SPA.git"
read -p "URL: " REPO_URL

if [ -z "$REPO_URL" ]; then
    print_warning "URL non fournie. Utilisation de l'URL par défaut..."
    REPO_URL="https://github.com/Steevi/Gabomazone_SPA.git"
fi

# Configurer le remote
print_message "Configuration du remote origin..."
git remote remove origin 2>/dev/null || true
git remote add origin "$REPO_URL"

# Ajouter tous les fichiers
print_message "Ajout des fichiers..."
git add .

# Commit
print_message "Création du commit..."
git commit -m "Update: Gabomazone E-commerce SPA

- Backend Django API complet avec authentification
- Frontend React mobile-first avec design Addina
- Intégration paiements multiples (Stripe, PayPal, AirtelMoney)
- Chat en direct avec Socket.IO
- Dashboard vendeur et super admin
- Configuration Docker et scripts de lancement
- Documentation API complète
- Compatible Node.js 12+ et Python 3.8+"

# Push vers GitHub
print_message "Push vers GitHub..."
git branch -M main
git push -u origin main

if [ $? -eq 0 ]; then
    print_message "✅ Code poussé avec succès sur GitHub !"
    print_message "🌐 Repository: $REPO_URL"
else
    print_warning "❌ Erreur lors du push. Vérifiez votre configuration Git."
    print_warning "Assurez-vous d'avoir configuré votre nom et email Git :"
    print_warning "git config --global user.name 'Votre Nom'"
    print_warning "git config --global user.email 'votre@email.com'"
fi
