#!/bin/bash

# Script d'entrée pour le conteneur frontend React
set -e

echo "🚀 Démarrage du frontend Gabomazone dans Docker..."

# Vérifier que les variables d'environnement sont définies
if [ -z "$REACT_APP_API_URL" ]; then
    echo "⚠️  REACT_APP_API_URL non définie, utilisation de la valeur par défaut"
    export REACT_APP_API_URL=http://localhost:8000/api
fi

if [ -z "$REACT_APP_SOCKET_URL" ]; then
    echo "⚠️  REACT_APP_SOCKET_URL non définie, utilisation de la valeur par défaut"
    export REACT_APP_SOCKET_URL=http://localhost:8000
fi

# Créer le fichier .env si il n'existe pas
if [ ! -f ".env" ]; then
    echo "📝 Création du fichier .env..."
    cat > .env << EOF
REACT_APP_API_URL=${REACT_APP_API_URL}
REACT_APP_SOCKET_URL=${REACT_APP_SOCKET_URL}
REACT_APP_APP_NAME=${REACT_APP_APP_NAME:-Gabomazone}
REACT_APP_STRIPE_PUBLISHABLE_KEY=${REACT_APP_STRIPE_PUBLISHABLE_KEY:-pk_test_your_stripe_key_here}
REACT_APP_PAYPAL_CLIENT_ID=${REACT_APP_PAYPAL_CLIENT_ID:-your_paypal_client_id_here}
REACT_APP_AIRTEL_MONEY_CLIENT_ID=${REACT_APP_AIRTEL_MONEY_CLIENT_ID:-your_airtel_money_client_id_here}
REACT_APP_ENVIRONMENT=${NODE_ENV:-development}
REACT_APP_DEBUG=${REACT_APP_DEBUG:-true}
EOF
fi

# Vérifier les vulnérabilités
echo "🔍 Vérification des vulnérabilités..."
npm audit --audit-level=moderate || true

# Attendre que le backend soit disponible
echo "⏳ Attente du backend..."
until curl -f http://backend:8000/api/ >/dev/null 2>&1; do
    echo "Backend non disponible, attente..."
    sleep 2
done

echo "✅ Backend disponible!"

# Démarrer l'application
echo "✅ Frontend prêt! Démarrage sur le port 3000"
echo "🌐 Application disponible sur: http://localhost:3000"

# Démarrer le serveur de développement
exec npm start

