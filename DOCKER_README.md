# 🐳 Gabomazone - Déploiement Docker

Ce guide explique comment déployer l'application Gabomazone en utilisant Docker et Docker Compose.

## 📋 Prérequis

- Docker 20.10+
- Docker Compose 2.0+
- Git

## 🚀 Démarrage rapide

### 1. Cloner le projet
```bash
git clone <repository-url>
cd Gabomazone_SPA
```

### 2. Lancer l'application complète
```bash
./start_gabomazone.sh
```

Cette commande va :
- Construire toutes les images Docker
- Démarrer PostgreSQL et Redis
- Démarrer le backend Django
- Démarrer le frontend React
- Configurer Nginx comme reverse proxy

### 3. Accéder à l'application
- **Application principale** : http://localhost
- **Frontend React** : http://localhost:3000
- **Backend API** : http://localhost:8000
- **Documentation API** : http://localhost:8000/api/docs/
- **Interface Admin** : http://localhost:8000/admin/

## 🔧 Services disponibles

### Backend Django
- **Port** : 8000
- **Base de données** : PostgreSQL
- **Cache** : Redis
- **API REST** : Documentation Swagger disponible

### Frontend React
- **Port** : 3000
- **Mode** : Développement avec hot reload
- **Build** : Optimisé pour la production

### Base de données PostgreSQL
- **Port** : 5432
- **Base** : gabomazone
- **Utilisateur** : gabomazone
- **Mot de passe** : gabomazone123

### Cache Redis
- **Port** : 6379
- **Utilisation** : Cache et tâches asynchrones

### Reverse Proxy Nginx
- **Port** : 80
- **Fonctionnalités** : Load balancing, SSL, compression

## 📝 Commandes utiles

### Gestion des conteneurs
```bash
# Voir le statut des services
docker-compose ps

# Voir les logs
docker-compose logs -f

# Voir les logs d'un service spécifique
docker-compose logs -f backend
docker-compose logs -f frontend

# Arrêter l'application
docker-compose down

# Redémarrer un service
docker-compose restart backend

# Reconstruire les images
docker-compose build --no-cache
```

### Accès aux conteneurs
```bash
# Accéder au shell du backend
docker-compose exec backend bash

# Accéder au shell du frontend
docker-compose exec frontend sh

# Accéder à la base de données
docker-compose exec db psql -U gabomazone -d gabomazone
```

### Gestion des données
```bash
# Sauvegarder la base de données
docker-compose exec db pg_dump -U gabomazone gabomazone > backup.sql

# Restaurer la base de données
docker-compose exec -T db psql -U gabomazone -d gabomazone < backup.sql

# Nettoyer les volumes
docker-compose down -v
```

## 🔒 Configuration de sécurité

### Variables d'environnement
Créez un fichier `.env` à la racine du projet :

```env
# Base de données
DATABASE_URL=postgresql://gabomazone:gabomazone123@db:5432/gabomazone
REDIS_URL=redis://redis:6379/0

# Django
SECRET_KEY=your-super-secret-key-here
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.com

# Paiements
STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key
STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable_key
PAYPAL_CLIENT_ID=your_paypal_client_id
PAYPAL_CLIENT_SECRET=your_paypal_client_secret

# Frontend
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_SOCKET_URL=http://localhost:8000
```

## 🚀 Déploiement en production

### 1. Configuration SSL
```bash
# Ajouter les certificats SSL dans le dossier ssl/
mkdir ssl
# Copier vos certificats SSL
cp your-cert.pem ssl/
cp your-key.pem ssl/
```

### 2. Optimisation des performances
```bash
# Construire les images en mode production
docker-compose -f docker-compose.prod.yml build

# Démarrer en mode production
docker-compose -f docker-compose.prod.yml up -d
```

### 3. Monitoring
```bash
# Voir l'utilisation des ressources
docker stats

# Voir les logs en temps réel
docker-compose logs -f --tail=100
```

## 🐛 Dépannage

### Problèmes courants

#### Le backend ne démarre pas
```bash
# Vérifier les logs
docker-compose logs backend

# Vérifier la base de données
docker-compose exec db pg_isready -U gabomazone
```

#### Le frontend ne se connecte pas au backend
```bash
# Vérifier que le backend est accessible
curl http://localhost:8000/api/

# Vérifier les variables d'environnement
docker-compose exec frontend env | grep REACT_APP
```

#### Problèmes de permissions
```bash
# Réparer les permissions
sudo chown -R $USER:$USER .
chmod +x *.sh
```

### Nettoyage complet
```bash
# Arrêter et supprimer tous les conteneurs
docker-compose down -v

# Supprimer toutes les images
docker system prune -a

# Supprimer les volumes
docker volume prune
```

## 📊 Monitoring et logs

### Logs centralisés
```bash
# Voir tous les logs
docker-compose logs -f

# Filtrer par service
docker-compose logs -f backend | grep ERROR
```

### Métriques de performance
```bash
# Utilisation des ressources
docker stats

# Espace disque
docker system df
```

## 🔄 Mise à jour de l'application

```bash
# Récupérer les dernières modifications
git pull

# Reconstruire et redémarrer
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## 📞 Support

Pour toute question ou problème :
1. Vérifiez les logs : `docker-compose logs -f`
2. Consultez la documentation API : http://localhost:8000/api/docs/
3. Vérifiez le statut des services : `docker-compose ps`

---

**Gabomazone** - E-Commerce Multivendeur avec Docker 🚀

