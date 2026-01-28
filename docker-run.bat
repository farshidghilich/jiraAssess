@echo off
echo Starting Jira Quality Checker with Docker...

REM Check if .env file exists
if not exist .env (
    echo Creating .env file from template...
    copy env.docker.template .env
    echo.
    echo Please edit .env file with your Jira credentials before running again.
    echo Set JIRA_URL and JIRA_PERSONAL_ACCESS_TOKEN
    pause
    exit /b 1
)

REM Create reports directory if it doesn't exist
if not exist reports mkdir reports

REM Start Docker Compose
echo Building and starting containers...
docker-compose up -d

REM Check if containers started successfully
docker-compose ps

echo.
echo Application is starting up...
echo Please wait 30 seconds for the application to be ready.
timeout /t 30 /nobreak > nul

echo.
echo Opening web browser...
start http://localhost:5000

echo.
echo Application is running at: http://localhost:5000
echo.
echo To view logs: docker-compose logs -f
echo To stop: docker-compose down
echo.
pause
