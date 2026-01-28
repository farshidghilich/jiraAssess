# 🐳 Docker Setup for Jira Quality Checker

## Quick Summary

Your Jira Quality Checker application is now fully containerized with Docker!

### Files Created/Updated:

1. **`Dockerfile`** - Main Docker image definition
2. **`Dockerfile.prod`** - Production-optimized image
3. **`docker-compose.yml`** - Multi-container orchestration
4. **`docker-build.ps1`** - Windows PowerShell build script
5. **`docker-build.sh`** - Linux/Mac bash build script
6. **`docker-quick-start.sh`** - Quick start script
7. **`.dockerignore`** - Docker build exclusions

## 🚀 Quick Start (Windows)

### Option 1: One-Command Setup

```powershell
cd C:\Users\user1120\Desktop\APP\jiraAssess
.\docker-build.ps1
```

### Option 2: Manual Steps

```powershell
# 1. Build the image
docker build -t jira-quality-checker:latest .

# 2. Run the container
docker run -d `
  --name jira-checker `
  --env-file .env `
  -p 5000:5000 `
  -v "$(Get-Location)/reports:/app/reports" `
  jira-quality-checker:latest

# 3. Access the app
Start-Process http://localhost:5000
```

### Option 3: Docker Compose (Easiest)

```powershell
docker-compose up -d
```

## 🚀 Quick Start (Mac/Linux)

```bash
cd ~/Desktop/APP/jiraAssess

# Option 1: Quick start script
chmod +x docker-quick-start.sh
./docker-quick-start.sh

# Option 2: Manual
docker build -t jira-quality-checker:latest .
docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest

# Option 3: Docker Compose
docker-compose up -d
```

## 📋 What's Inside the Docker Image

```
jira-quality-checker:latest (≈500MB)
├── Python 3.10-slim
├── Flask web application
├── Gunicorn application server
├── All Python dependencies
├── Static files (CSS, JS, HTML)
└── Report generation tools
```

## 🔗 Access the Application

After running the container:

- **Web Interface**: http://localhost:5000
- **Reports**: Stored in `./reports/` (persistent)
- **Logs**: Stored in `./logs/` (persistent)

## 📊 Docker Commands Cheat Sheet

### Container Management

```powershell
docker ps                          # List running containers
docker ps -a                       # List all containers
docker logs jira-checker           # View logs
docker logs -f jira-checker        # Follow logs (live)
docker stop jira-checker           # Stop container
docker start jira-checker          # Start container
docker restart jira-checker        # Restart container
docker rm jira-checker             # Remove container
docker exec -it jira-checker bash  # Enter container shell
```

### Image Management

```powershell
docker images                      # List images
docker rmi jira-quality-checker    # Remove image
docker build -t name:tag .         # Build image
docker tag source:tag dest:tag     # Tag image
```

### Docker Compose

```powershell
docker-compose up -d               # Start services
docker-compose down                # Stop services
docker-compose logs -f             # View logs
docker-compose ps                  # List services
```

## 🔒 Configuration

### Required Environment Variables

Your `.env` file must contain:

```env
JIRA_URL=https://jira.bz91.ir
JIRA_USERNAME=your-username
JIRA_PASSWORD=your-password
```

The container reads these automatically from `.env` at startup.

### Volume Mounts

The container persists data using volumes:

```
Host Machine          Container
./reports/     ←→    /app/reports
./logs/        ←→    /app/logs
```

Reports and logs generated inside the container are automatically saved to your local machine.

## 🛠️ Troubleshooting

### Container Won't Start

```powershell
# 1. Check logs
docker logs jira-checker

# 2. Verify .env file exists and has correct values
cat .env

# 3. Check if port 5000 is available
netstat -ano | findstr :5000
```

### Can't Access http://localhost:5000

```powershell
# 1. Verify container is running
docker ps | findstr jira-checker

# 2. Check container status
docker ps -a | findstr jira-checker

# 3. Try localhost:5000 in browser
# 4. Try 127.0.0.1:5000
# 5. Check Docker logs
docker logs jira-checker
```

### Port 5000 Already in Use

```powershell
# Use a different port
docker run -p 8080:5000 jira-quality-checker:latest
# Then access: http://localhost:8080
```

### Need to Edit .env Inside Container

```powershell
docker exec -it jira-checker bash
# Now you can edit files inside the container
```

## 📦 Production Deployment

### Production Image (Optimized)

```powershell
docker build -f Dockerfile.prod -t jira-quality-checker:prod .
docker run -d --env-file .env -p 5000:5000 jira-quality-checker:prod
```

### With Docker Compose (Production)

```powershell
docker-compose --profile production up -d
```

This includes:

- Flask app
- Nginx reverse proxy
- Health checks
- Auto-restart

### Resource Limits

```powershell
docker run -d `
  --memory="1g" `
  --cpus="2" `
  --env-file .env `
  -p 5000:5000 `
  jira-quality-checker:latest
```

## 🧹 Cleanup

```powershell
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove everything (⚠️ WARNING: Removes all Docker data!)
docker system prune -a
```

## 📈 Monitoring

### View Resource Usage

```powershell
docker stats jira-checker
```

### Health Check Status

```powershell
docker inspect --format='{{.State.Health.Status}}' jira-checker
```

### View detailed info

```powershell
docker inspect jira-checker
```

## 🔄 Updates

When you update the application code:

```powershell
# 1. Rebuild the image
docker build -t jira-quality-checker:latest .

# 2. Remove old container
docker rm -f jira-checker

# 3. Run new container
docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest
```

Or with docker-compose:

```powershell
docker-compose down
docker-compose up -d
```

## 📚 More Information

- **General Docker Guide**: See `DOCKER_GUIDE.md`
- **Deployment Details**: See `DOCKER_DEPLOYMENT.md`
- **Docker Docs**: https://docs.docker.com/
- **Docker Compose Docs**: https://docs.docker.com/compose/

## ✅ Setup Complete!

Your Jira Quality Checker is now ready to run in Docker:

```powershell
# Get started immediately
docker-compose up -d

# Or use the manual commands above
```

Visit **http://localhost:5000** to access your application! 🎉
