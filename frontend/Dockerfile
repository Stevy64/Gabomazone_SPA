# Dockerfile pour le frontend React
FROM node:18-alpine

# Variables d'environnement
ENV NODE_ENV=production
ENV REACT_APP_API_URL=http://localhost:8000/api
ENV REACT_APP_SOCKET_URL=http://localhost:8000
ENV REACT_APP_APP_NAME=Gabomazone

# Création du répertoire de travail
WORKDIR /app

# Copie des fichiers de dépendances
COPY package*.json ./

# Installation des dépendances
RUN npm ci --only=production

# Copie du code source
COPY . .

# Création d'un utilisateur non-root
RUN addgroup -g 1001 -S nodejs \
    && adduser -S nextjs -u 1001

# Changement de propriétaire des fichiers
RUN chown -R nextjs:nodejs /app
USER nextjs

# Exposition du port
EXPOSE 3000

# Script de démarrage
COPY docker-entrypoint.sh /app/
RUN chmod +x /app/docker-entrypoint.sh

# Commande par défaut
CMD ["/app/docker-entrypoint.sh"]

