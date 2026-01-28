# Docker Setup Guide - Jira Quality Checker

## Quick Start

### Prerequisites

- Docker installed ([Download Docker Desktop](https://www.docker.com/products/docker-desktop))
- `.env` file configured with Jira credentials

### Windows Users

**Option 1: PowerShell Script**

```powershell
.\docker-build.ps1
```

**Option 2: Manual Commands**

```powershell
# Build the image
docker build -t jira-quality-checker:latest .

# Run the container
docker run -it --name jira-checker `
    --env-file .env `
    -p 5000:5000 `
    -v "$(Get-Location)/reports:/app/reports" `
    -v "$(Get-Location)/logs:/app/logs" `
    jira-quality-checker:latest
```

### Mac/Linux Users

**Option 1: Bash Script**

```bash
chmod +x docker-build.sh
./docker-build.sh
```

**Option 2: Manual Commands**

```bash
# Build the image
docker build -t jira-quality-checker:latest .

# Run the container
docker run -it --name jira-checker \
    --env-file .env \
    -p 5000:5000 \
    -v $(pwd)/reports:/app/reports \
    -v $(pwd)/logs:/app/logs \
    jira-quality-checker:latest
```

## Using Docker Compose (Recommended)

### Option 1: Development Mode

```bash
docker-compose up -d
```

### Option 2: Production Mode (with Nginx reverse proxy)

```bash
docker-compose --profile production up -d
```

### View Logs

```bash
docker-compose logs -f jira-quality-checker
```

### Stop the services

```bash
docker-compose down
```

## Accessing the Application

- **Web Interface**: http://localhost:5000
- **Reports**: Stored in `./reports/` directory
- **Logs**: Stored in `./logs/` directory

## Environment Configuration

The container uses your `.env` file for configuration:

```env
JIRA_URL=https://jira.bz91.ir
JIRA_USERNAME=your-username
JIRA_PASSWORD=your-password
JIRA_PERSONAL_ACCESS_TOKEN=optional-if-supported
```

**⚠️ Important**: Make sure your `.env` file is configured BEFORE running the container!

## Container Management

### View running containers

```bash
docker ps
```

### Stop the container

```bash
docker stop jira-checker
```

### Start the container

```bash
docker start jira-checker
```

### Remove the container

```bash
docker rm jira-checker
```

### View container logs

```bash
docker logs -f jira-checker
```

### Execute commands in running container

```bash
docker exec -it jira-checker bash
```

## Building a New Image

If you make code changes, rebuild the image:

```bash
# Remove old image
docker rmi jira-quality-checker:latest

# Build new image
docker build -t jira-quality-checker:latest .
```

## Troubleshooting

### Port Already in Use

If port 5000 is already in use:

```bash
# Windows
netstat -ano | findstr :5000

# Mac/Linux
lsof -i :5000
```

Use a different port:

```bash
docker run -p 8080:5000 jira-quality-checker:latest
```

### Permission Errors

On Mac/Linux, ensure you have Docker permissions:

```bash
sudo usermod -aG docker $USER
```

### .env File Not Found

Copy from example:

```bash
cp env_example.txt .env
```

Then edit `.env` with your credentials.

## Production Deployment

### With Nginx Reverse Proxy

```bash
docker-compose --profile production up -d
```

This starts:

- Flask app on internal network
- Nginx on port 80 and 443
- Health checks enabled

### Nginx Configuration

Edit `nginx.conf` for your domain and SSL settings.

### SSL Certificates

Place your certificates in `./ssl/` directory:

- `./ssl/server.crt`
- `./ssl/server.key`

## Resource Limits

To limit container resources:

```bash
docker run --memory="512m" --cpus="1" jira-quality-checker:latest
```

## Health Check

The container includes a health check that runs every 30 seconds:

```bash
docker ps --format "table {{.Names}}\t{{.Status}}"
```

Look for `(healthy)` status.

## More Information

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- See `DOCKER_DEPLOYMENT.md` for advanced configurations
