#!/bin/bash
# Docker build and deployment script for Jira Quality Checker

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Jira Quality Checker - Docker Build${NC}"
echo -e "${BLUE}========================================${NC}"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

# Build the image
echo -e "${GREEN}1. Building Docker image...${NC}"
docker build -t jira-quality-checker:latest .

if [ $? -ne 0 ]; then
    echo -e "${RED}Failed to build Docker image${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Image built successfully!${NC}"

# Check for .env file
if [ ! -f ".env" ]; then
    echo -e "${RED}⚠️  .env file not found!${NC}"
    echo -e "${BLUE}Creating .env from env_example.txt...${NC}"
    cp env_example.txt .env
    echo -e "${BLUE}Please update the .env file with your Jira credentials${NC}"
fi

echo -e "${GREEN}2. Running Docker container...${NC}"
docker run -it --name jira-checker \
    --env-file .env \
    -p 5000:5000 \
    -v $(pwd)/reports:/app/reports \
    -v $(pwd)/logs:/app/logs \
    jira-quality-checker:latest

echo -e "${GREEN}✅ Docker container running!${NC}"
echo -e "${BLUE}Access the app at: http://localhost:5000${NC}"
