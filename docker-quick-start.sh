#!/bin/bash
# Quick Docker Build and Run - Mac/Linux

set -e

echo "=================================================="
echo "  Jira Quality Checker - Docker Quick Start"
echo "=================================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check Docker
echo "Checking Docker installation..."
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Docker found${NC}"
echo ""

# Check .env
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env file not found${NC}"
    if [ -f "env_example.txt" ]; then
        cp env_example.txt .env
        echo -e "${GREEN}✅ Created .env from env_example.txt${NC}"
        echo -e "${YELLOW}⚠️  Please edit .env with your Jira credentials${NC}"
    fi
fi
echo ""

# Build
echo "Building Docker image..."
docker build -t jira-quality-checker:latest .
echo -e "${GREEN}✅ Image built${NC}"
echo ""

# Stop existing
if docker ps -a | grep -q jira-checker; then
    echo "Removing existing container..."
    docker rm -f jira-checker
fi

# Run
echo "Starting container..."
docker run -d \
    --name jira-checker \
    --env-file .env \
    -p 5000:5000 \
    -v "$(pwd)/reports:/app/reports" \
    -v "$(pwd)/logs:/app/logs" \
    jira-quality-checker:latest

echo -e "${GREEN}✅ Container started${NC}"
echo ""
echo "=================================================="
echo "  🎉 Jira Quality Checker is running!"
echo "=================================================="
echo ""
echo "Open your browser: http://localhost:5000"
echo ""
echo "Useful commands:"
echo "  docker logs -f jira-checker          # View logs"
echo "  docker ps                            # List containers"
echo "  docker stop jira-checker             # Stop container"
echo "  docker start jira-checker            # Start container"
echo ""
