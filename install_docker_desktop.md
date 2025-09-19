# 🐳 Installation de Docker Desktop pour Windows

## Option recommandée : Docker Desktop

### 1. Télécharger Docker Desktop
- Allez sur : https://www.docker.com/products/docker-desktop/
- Téléchargez Docker Desktop pour Windows
- Installez l'application

### 2. Configurer WSL2 Integration
1. Ouvrez Docker Desktop
2. Allez dans Settings > Resources > WSL Integration
3. Activez "Enable integration with my default WSL distro"
4. Activez l'intégration pour votre distribution WSL2
5. Cliquez sur "Apply & Restart"

### 3. Redémarrer WSL2
Dans PowerShell (en tant qu'administrateur) :
```powershell
wsl --shutdown
wsl
```

### 4. Vérifier l'installation
```bash
docker --version
docker-compose --version
```

## Alternative : Installation directe dans WSL2

Si vous préférez installer Docker directement dans WSL2 :

```bash
# Exécuter le script d'installation
chmod +x install_docker_wsl2.sh
./install_docker_wsl2.sh
```

## Test de l'installation

```bash
# Tester Docker
docker run hello-world

# Tester Docker Compose
docker-compose --version
```

## Si Docker n'est toujours pas disponible

Utilisez le script de lancement local :

```bash
chmod +x start_gabomazone_local.sh
./start_gabomazone_local.sh
```

Ce script lance l'application sans Docker en utilisant Python et Node.js directement.
