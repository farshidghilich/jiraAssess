#!/bin/bash

echo "Starting Jira Quality Checker with Docker..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp env.docker.template .env
    echo ""
    echo "Please edit .env file with your Jira credentials before running again."
    echo "Set JIRA_URL and JIRA_PERSONAL_ACCESS_TOKEN"
    exit 1
fi

# Create reports directory if it doesn't exist
mkdir -p reports
mkdir -p logs

# Start Docker Compose
echo "Building and starting containers..."
docker-compose up -d

# Check if containers started successfully
docker-compose ps

echo ""
echo "Application is starting up..."
echo "Please wait 30 seconds for the application to be ready."
sleep 30

echo ""
echo "Application is running at: http://localhost:5000"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"
echo ""

# Try to open browser (Linux/macOS)
if command -v xdg-open > /dev/null; then
    xdg-open http://localhost:5000
elif command -v open > /dev/null; then
    open http://localhost:5000
else
    echo "Please open http://localhost:5000 in your browser"
fi
