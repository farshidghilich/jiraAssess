# Docker build and deployment script for Windows
# Jira Quality Checker Docker Setup

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Jira Quality Checker - Docker Build" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
$dockerInstalled = docker --version 2>$null
if (-not $dockerInstalled) {
    Write-Host "Docker is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Docker Desktop from: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

Write-Host "Docker found: $dockerInstalled" -ForegroundColor Green

# Build the image
Write-Host ""
Write-Host "1. Building Docker image..." -ForegroundColor Green
docker build -t jira-quality-checker:latest .

if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to build Docker image" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Image built successfully!" -ForegroundColor Green

# Check for .env file
Write-Host ""
if (-not (Test-Path ".env")) {
    Write-Host "⚠️  .env file not found!" -ForegroundColor Yellow
    if (Test-Path "env_example.txt") {
        Write-Host "Creating .env from env_example.txt..." -ForegroundColor Cyan
        Copy-Item "env_example.txt" ".env"
        Write-Host "Please update the .env file with your Jira credentials" -ForegroundColor Yellow
    }
}

# Stop existing container if running
Write-Host ""
Write-Host "Checking for existing containers..." -ForegroundColor Cyan
$existingContainer = docker ps -a -q -f name=jira-checker 2>$null
if ($existingContainer) {
    Write-Host "Removing existing container..." -ForegroundColor Yellow
    docker rm -f jira-checker 2>$null
}

# Run the container
Write-Host ""
Write-Host "2. Running Docker container..." -ForegroundColor Green
docker run -it --name jira-checker `
    --env-file .env `
    -p 5000:5000 `
    -v "$(Get-Location)/reports:/app/reports" `
    -v "$(Get-Location)/logs:/app/logs" `
    jira-quality-checker:latest

Write-Host ""
Write-Host "✅ Docker container running!" -ForegroundColor Green
Write-Host "Access the app at: http://localhost:5000" -ForegroundColor Cyan
