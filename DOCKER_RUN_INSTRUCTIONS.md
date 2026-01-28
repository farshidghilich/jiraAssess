# Docker Build and Run Instructions

## Prerequisites Check

Before starting, ensure you have:

```powershell
# 1. Docker installed and running
docker --version
# Should show: Docker version X.X.X

# 2. .env file exists with Jira credentials
Test-Path .env
# Should show: True

# 3. You're in the correct directory
Get-Location
# Should show: C:\Users\user1120\Desktop\APP\jiraAssess
```

## Step-by-Step Build Instructions

### Method 1: Using PowerShell Script (Easiest)

```powershell
# Navigate to the app directory
cd C:\Users\user1120\Desktop\APP\jiraAssess

# Run the build script
.\docker-build.ps1
```

✅ **This will:**

1. Check Docker is installed
2. Build the image
3. Stop any existing container
4. Run a new container
5. Display the access URL

### Method 2: Using Docker Compose (Recommended)

```powershell
# Navigate to the app directory
cd C:\Users\user1120\Desktop\APP\jiraAssess

# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f jira-quality-checker
```

✅ **This will:**

1. Build the image
2. Start the Flask app container
3. Optionally start Nginx (with --profile production)
4. Set up volumes for reports and logs

### Method 3: Manual Docker Commands

```powershell
# Navigate to the app directory
cd C:\Users\user1120\Desktop\APP\jiraAssess

# Step 1: Build the image
docker build -t jira-quality-checker:latest .

# Expected output:
# [+] Building 60.2s (12/12) FINISHED
#  => [1/10] FROM python:3.10-slim
#  => [2/10] WORKDIR /app
#  => [3/10] COPY requirements.txt .
#  ...
#  => [12/12] RUN CMD
# Successfully tagged jira-quality-checker:latest

# Step 2: Run the container
docker run -d `
  --name jira-checker `
  --env-file .env `
  -p 5000:5000 `
  -v "$(Get-Location)/reports:/app/reports" `
  -v "$(Get-Location)/logs:/app/logs" `
  jira-quality-checker:latest

# Expected output:
# <container-id-hash>

# Step 3: Verify it's running
docker ps

# Expected output shows jira-checker in the list
```

## After Build - Access the Application

### 1. Open Web Browser

```
http://localhost:5000
```

### 2. You should see:

- Jira Quality Checker Web Interface
- Project dropdown
- Sprint dropdown
- User selector
- Quality check button

### 3. Generate Your First Report

1. Select a project (e.g., "APP")
2. Select a sprint
3. Select a user
4. Click "Check Quality"
5. View the results

## Monitoring the Container

### View Live Logs

```powershell
docker logs -f jira-checker
```

### Check Container Status

```powershell
docker ps

# Should show jira-checker running on 0.0.0.0:5000
```

### Monitor Resource Usage

```powershell
docker stats jira-checker

# Shows CPU, memory, network usage in real-time
```

## Common Issues and Solutions

### Issue: "Docker is not installed"

**Solution**: Install Docker Desktop from https://www.docker.com/products/docker-desktop

### Issue: "Port 5000 already in use"

**Solution**: Use a different port

```powershell
docker run -p 8080:5000 jira-quality-checker:latest
# Access at: http://localhost:8080
```

### Issue: "Container exits immediately"

**Solution**: Check logs for errors

```powershell
docker logs jira-checker
```

### Issue: "Can't access http://localhost:5000"

**Solution**:

```powershell
# 1. Verify container is running
docker ps | findstr jira-checker

# 2. Check if port is open
netstat -ano | findstr :5000

# 3. Try with IP address
http://127.0.0.1:5000

# 4. Restart container
docker restart jira-checker
```

### Issue: ".env file not found"

**Solution**: Create it

```powershell
Copy-Item env_example.txt .env
notepad .env  # Edit with your credentials
```

## Useful Docker Commands

```powershell
# View container logs
docker logs jira-checker

# Follow logs in real-time
docker logs -f jira-checker

# Stop the container
docker stop jira-checker

# Start the container
docker start jira-checker

# Restart the container
docker restart jira-checker

# Remove the container
docker rm jira-checker

# View all containers
docker ps -a

# View all images
docker images

# Remove the image
docker rmi jira-quality-checker:latest

# Execute command in container
docker exec jira-checker ls -la /app

# Get container statistics
docker stats jira-checker

# Inspect container
docker inspect jira-checker
```

## Updating the Application

When you update code:

```powershell
# 1. Rebuild the image
docker build -t jira-quality-checker:latest .

# 2. Stop and remove old container
docker stop jira-checker
docker rm jira-checker

# 3. Run new container
docker run -d --name jira-checker --env-file .env -p 5000:5000 jira-quality-checker:latest
```

Or with docker-compose:

```powershell
docker-compose down
docker-compose up -d
```

## Production Deployment

For production use:

```powershell
# Build production image
docker build -f Dockerfile.prod -t jira-quality-checker:prod .

# Run with limits
docker run -d `
  --name jira-checker-prod `
  --env-file .env `
  -p 5000:5000 `
  --memory="1g" `
  --cpus="2" `
  --restart=unless-stopped `
  jira-quality-checker:prod
```

## Health Checks

The container has automatic health checks:

```powershell
# Check health status
docker inspect --format='{{.State.Health.Status}}' jira-checker
# Output: healthy, unhealthy, or starting
```

## Next Steps

✅ Your Docker setup is complete!

1. **Run the container** using one of the methods above
2. **Access** http://localhost:5000
3. **Verify** the web interface loads
4. **Configure** Jira projects and credentials
5. **Generate** quality reports

## Support

If you encounter issues:

1. **Check logs**: `docker logs jira-checker`
2. **Verify .env**: `cat .env`
3. **Check Docker**: `docker ps`
4. **Restart**: `docker restart jira-checker`
5. **Check port**: `netstat -ano | findstr :5000`

Your Jira Quality Checker is now containerized and ready to deploy! 🐳🎉
