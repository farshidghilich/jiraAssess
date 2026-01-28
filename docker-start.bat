@echo off
echo 🐳 Starting Enhanced Jira Quality Checker...
echo.

REM Check if Docker is running
docker version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running. Please start Docker Desktop first.
    pause
    exit /b 1
)

REM Check if .env exists
if not exist .env (
    echo 📝 Creating .env file...
    if exist env_example.txt (
        copy env_example.txt .env >nul
        echo ✅ Created .env file from template
        echo.
        echo ⚠️  Please edit .env file with your Jira credentials:
        echo    - JIRA_URL=https://jira.bz91.ir/
        echo    - JIRA_PERSONAL_ACCESS_TOKEN=your_token_here
        echo.
        notepad .env
        echo.
        echo Press any key after saving your credentials...
        pause >nul
    ) else (
        echo ❌ env_example.txt not found. Please create .env manually.
        pause
        exit /b 1
    )
)

REM Create directories
if not exist reports mkdir reports
if not exist logs mkdir logs

echo 🔨 Building and starting containers...
docker-compose up -d --build

if errorlevel 1 (
    echo ❌ Failed to start containers. Check the error above.
    pause
    exit /b 1
)

echo.
echo ⏳ Waiting for application to start...
timeout /t 15 /nobreak >nul

REM Check if container is running
docker-compose ps | findstr "Up" >nul
if errorlevel 1 (
    echo ❌ Container failed to start. Checking logs...
    docker-compose logs
    pause
    exit /b 1
)

echo.
echo ✅ Application is running!
echo.
echo 🌐 Web Interface: http://localhost:5000
echo 📊 Features:
echo    - Enhanced quality reports with worklogs and comments
echo    - Project/Sprint/User filtering
echo    - Real-time progress tracking
echo    - Downloadable CSV/JSON reports
echo.
echo 🛠️  Useful commands:
echo    docker-compose logs -f    (view logs)
echo    docker-compose down       (stop application)
echo    docker-compose restart    (restart application)
echo.

REM Try to open browser
start http://localhost:5000 2>nul

echo Press any key to exit...
pause >nul
