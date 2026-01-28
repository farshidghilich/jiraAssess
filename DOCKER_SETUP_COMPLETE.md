# Docker Setup Complete ✅

Your Jira Quality Checker application is now fully containerized with Docker!

## What Was Created

### Docker Files:

1. **`Dockerfile`** - Development image
2. **`Dockerfile.prod`** - Production-optimized image
3. **`docker-compose.yml`** - Multi-container orchestration with Nginx
4. **`.dockerignore`** - Build optimization

### Build Scripts:

1. **`docker-build.ps1`** - Windows PowerShell automated build/run
2. **`docker-build.sh`** - Linux/Mac bash automated build/run
3. **`docker-quick-start.sh`** - Quick start for Mac/Linux

### Documentation:

1. **`README_DOCKER_SETUP.md`** - Complete setup guide
2. **`DOCKER_RUN_INSTRUCTIONS.md`** - Step-by-step instructions
3. **`DOCKER_GUIDE.md`** - Comprehensive Docker guide

## 🚀 Quick Start (Choose One)

### Option 1: PowerShell Script (Windows)

```powershell
cd C:\Users\user1120\Desktop\APP\jiraAssess
.\docker-build.ps1
```

### Option 2: Docker Compose (All Platforms)

```bash
cd C:\Users\user1120\Desktop\APP\jiraAssess
docker-compose up -d
```

### Option 3: Manual Build (All Platforms)

```bash
# Build
docker build -t jira-quality-checker:latest .

# Run
docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest
```

## 📋 What the Docker Image Includes

```
jira-quality-checker:latest (~500MB)
├── Python 3.10-slim
├── Flask application
├── Gunicorn application server
├── All dependencies from requirements.txt
├── Static files (CSS, JS, HTML templates)
├── Reports generation tools
└── Health check support
```

## 🔗 Access Your Application

After running the container:

**Web Interface**: http://localhost:5000

Your Flask app will be available immediately on port 5000!

## 💾 Persistent Data

The Docker container automatically saves:

- **Reports**: `./reports/` directory
- **Logs**: `./logs/` directory

These directories are created automatically and mounted to the container.

## 🔒 Configuration

The container reads your `.env` file at startup:

```env
JIRA_URL=https://jira.bz91.ir
JIRA_USERNAME=your-username
JIRA_PASSWORD=your-password
```

**Important**: Make sure `.env` exists and is configured BEFORE running!

## 📊 Monitor Your Container

```powershell
# View running containers
docker ps

# View logs
docker logs jira-checker

# Follow logs live
docker logs -f jira-checker

# View resource usage
docker stats jira-checker
```

## 🛠️ Useful Commands

```powershell
# Stop container
docker stop jira-checker

# Start container
docker start jira-checker

# Restart container
docker restart jira-checker

# Remove container
docker rm jira-checker

# Enter container shell
docker exec -it jira-checker bash
```

## 🔄 Update Your Code

When you update application code:

```powershell
# Rebuild and restart with Docker Compose
docker-compose down
docker-compose up -d

# OR manually
docker stop jira-checker
docker rm jira-checker
docker build -t jira-quality-checker:latest .
docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest
```

## ✨ Features

✅ Automated builds with PowerShell and Bash scripts
✅ Docker Compose support for easy orchestration
✅ Production-ready Gunicorn application server
✅ Health checks enabled
✅ Persistent volume storage for reports/logs
✅ Non-root user for security
✅ Multi-stage builds for optimization
✅ Nginx reverse proxy support (production)

## 📚 Documentation

For detailed information, see:

- **`README_DOCKER_SETUP.md`** - Overview and cheat sheet
- **`DOCKER_RUN_INSTRUCTIONS.md`** - Step-by-step guide with troubleshooting
- **`DOCKER_GUIDE.md`** - Comprehensive Docker documentation

## ✅ Next Steps

1. **Build the image**:

   ```powershell
   docker build -t jira-quality-checker:latest .
   ```

2. **Run the container**:

   ```powershell
   docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest
   ```

3. **Access the app**:
   Open http://localhost:5000 in your browser

4. **Start generating reports!**

Your containerized Jira Quality Checker is ready to deploy! 🐳🎉

---

**For detailed instructions**, see `DOCKER_RUN_INSTRUCTIONS.md`
