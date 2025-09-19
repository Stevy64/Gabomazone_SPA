# Gabomazone - E-Commerce Multivendeur

![Gabomazone Logo](https://via.placeholder.com/200x80/0ea5e9/ffffff?text=Gabomazone)

Une application e-commerce multivendeur complète avec backend Django API et frontend React, inspirée du template Addina avec un design mobile-first moderne.

## 🚀 Fonctionnalités

### Backend (Django API)
- **API REST complète** avec Django REST Framework
- **Authentification JWT** sécurisée
- **Système de rôles** : Client, Vendeur, Super Admin
- **Gestion des produits** avec variantes, images, avis
- **Système de commandes** complet avec suivi
- **Panier et liste de souhaits** persistants
- **Système de coupons** de réduction
- **Interface d'administration** Django
- **Documentation API** avec Swagger/OpenAPI
- **Gestion des médias** et upload d'images

### Frontend (React + TypeScript)
- **Design mobile-first** responsive
- **Interface moderne** inspirée du template Addina
- **Navigation intuitive** avec menu mobile
- **Recherche avancée** de produits
- **Gestion d'état** avec Context API
- **Authentification** complète
- **Panier et wishlist** en temps réel
- **Paiement sécurisé** (intégration à venir)
- **Notifications** toast
- **Optimisation SEO** avec React Helmet

### Profils Utilisateurs
- **👤 Client** : Navigation, achat, gestion des commandes
- **🏪 Vendeur** : Gestion des produits, commandes, statistiques
- **👑 Super Admin** : Gestion de tous les utilisateurs et vendeurs

## 🛠️ Technologies Utilisées

### Backend
- **Django 4.2.7** - Framework web Python
- **Django REST Framework** - API REST
- **PostgreSQL** - Base de données (SQLite en développement)
- **JWT** - Authentification
- **Celery** - Tâches asynchrones
- **Redis** - Cache et broker de messages
- **Pillow** - Traitement d'images
- **drf-spectacular** - Documentation API

### Frontend
- **React 18** - Bibliothèque UI
- **TypeScript** - Typage statique
- **Tailwind CSS** - Framework CSS
- **React Router** - Navigation
- **React Query** - Gestion des données
- **Axios** - Client HTTP
- **Framer Motion** - Animations
- **React Hook Form** - Gestion des formulaires
- **React Hot Toast** - Notifications

## 📁 Structure du Projet

```
Gabomazone_SPA/
├── backend/                 # Backend Django
│   ├── gabomazone_api/     # Configuration principale
│   ├── apps/               # Applications Django
│   │   ├── accounts/       # Gestion des utilisateurs
│   │   ├── products/       # Gestion des produits
│   │   ├── orders/         # Gestion des commandes
│   │   ├── cart/           # Panier d'achat
│   │   └── wishlist/       # Liste de souhaits
│   ├── requirements.txt    # Dépendances Python
│   └── manage.py          # Script de gestion Django
├── frontend/               # Frontend React
│   ├── src/
│   │   ├── components/     # Composants React
│   │   ├── pages/          # Pages de l'application
│   │   ├── contexts/       # Contextes React
│   │   ├── services/       # Services API
│   │   ├── types/          # Types TypeScript
│   │   └── assets/         # Ressources statiques
│   ├── package.json        # Dépendances Node.js
│   └── tailwind.config.js  # Configuration Tailwind
└── README.md              # Documentation
```

## 🚀 Installation et Démarrage

### Prérequis
- Python 3.8+
- Node.js 16+
- npm ou yarn
- PostgreSQL (optionnel, SQLite par défaut)

### Backend

1. **Cloner le repository**
```bash
git clone https://github.com/votre-username/Gabomazone_SPA.git
cd Gabomazone_SPA
```

2. **Créer un environnement virtuel**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Configurer la base de données**
```bash
python manage.py makemigrations
python manage.py migrate
```

5. **Créer un superutilisateur**
```bash
python manage.py createsuperuser
```

6. **Démarrer le serveur**
```bash
python manage.py runserver
```

Le backend sera disponible sur `http://localhost:8000`

### Frontend

1. **Installer les dépendances**
```bash
cd frontend
npm install
```

2. **Démarrer le serveur de développement**
```bash
npm start
```

Le frontend sera disponible sur `http://localhost:3000`

## 📚 Documentation API

Une fois le backend démarré, la documentation API interactive est disponible :

- **Swagger UI** : `http://localhost:8000/api/docs/`
- **ReDoc** : `http://localhost:8000/api/redoc/`
- **Schema JSON** : `http://localhost:8000/api/schema/`

## 🔧 Configuration

### Variables d'environnement

Créer un fichier `.env` dans le dossier `backend/` :

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

### Configuration Frontend

Créer un fichier `.env` dans le dossier `frontend/` :

```env
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_APP_NAME=Gabomazone
```

## 🎨 Design et UX

### Inspiration
Le design s'inspire du template Addina avec :
- **Palette de couleurs moderne** : Bleu primaire, violet secondaire, jaune accent
- **Typographie claire** : Inter pour le texte, Poppins pour les titres
- **Animations fluides** : Transitions et micro-interactions
- **Mobile-first** : Optimisé pour les appareils mobiles

### Composants Clés
- **Header responsive** avec navigation mobile
- **Cartes de produits** avec actions rapides
- **Système de recherche** avancé
- **Panier et wishlist** persistants
- **Formulaires** avec validation
- **Notifications** toast élégantes

## 🚀 Fonctionnalités Avancées

### E-Commerce
- **Recherche intelligente** avec filtres
- **Système de recommandations**
- **Gestion des stocks** en temps réel
- **Calcul automatique** des taxes et frais
- **Coupons de réduction** flexibles
- **Suivi des commandes** complet

### Multivendeur
- **Dashboard vendeur** complet
- **Gestion des produits** avancée
- **Statistiques de vente**
- **Système de commission**
- **Validation des vendeurs**

### Administration
- **Interface d'administration** Django
- **Gestion des utilisateurs**
- **Modération des produits**
- **Statistiques globales**
- **Configuration système**

## 🧪 Tests

### Backend
```bash
cd backend
python manage.py test
```

### Frontend
```bash
cd frontend
npm test
```

## 📦 Déploiement

### Backend (Heroku)
```bash
# Installer Heroku CLI
# Configurer les variables d'environnement
# Déployer
git push heroku main
```

### Frontend (Netlify/Vercel)
```bash
# Build de production
npm run build

# Déployer le dossier build/
```

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📝 Changelog

### Version 1.0.0
- ✅ Authentification JWT complète
- ✅ Gestion des utilisateurs (Client, Vendeur, Admin)
- ✅ CRUD des produits avec images et variantes
- ✅ Système de commandes complet
- ✅ Panier et liste de souhaits
- ✅ API REST documentée
- ✅ Frontend React responsive
- ✅ Design mobile-first moderne

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 👥 Équipe

- **Développement** : Équipe Gabomazone
- **Design** : Inspiré du template Addina
- **Backend** : Django + DRF
- **Frontend** : React + TypeScript

## 📞 Support

Pour toute question ou problème :
- 📧 Email : support@gabomazone.com
- 💬 Discord : [Serveur Gabomazone](https://discord.gg/gabomazone)
- 📖 Documentation : [docs.gabomazone.com](https://docs.gabomazone.com)

---

**Gabomazone** - Votre marketplace de confiance 🛒✨