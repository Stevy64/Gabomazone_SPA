#!/bin/bash

# Script d'entrée pour le conteneur backend Django
set -e

echo "🚀 Démarrage du backend Gabomazone dans Docker..."

# Attendre que la base de données soit prête
echo "⏳ Attente de la base de données..."
while ! python manage.py dbshell --command="SELECT 1;" >/dev/null 2>&1; do
    echo "Base de données non disponible, attente..."
    sleep 2
done

echo "✅ Base de données disponible!"

# Appliquer les migrations
echo "📦 Application des migrations..."
python manage.py makemigrations
python manage.py migrate

# Créer un superutilisateur si il n'existe pas
echo "👤 Création du superutilisateur..."
python manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@gabomazone.com', 'admin123')
    print('Superutilisateur créé: admin/admin123')
else:
    print('Superutilisateur existe déjà')
EOF

# Collecter les fichiers statiques
echo "📁 Collecte des fichiers statiques..."
python manage.py collectstatic --noinput

# Vérifier la configuration
echo "🔍 Vérification de la configuration..."
python manage.py check

echo "✅ Backend prêt! Démarrage du serveur sur le port 8000"
echo "🌐 API disponible sur: http://localhost:8000/api/"
echo "📚 Documentation: http://localhost:8000/api/docs/"
echo "🔧 Admin: http://localhost:8000/admin/"

# Démarrer le serveur
exec python manage.py runserver 0.0.0.0:8000

