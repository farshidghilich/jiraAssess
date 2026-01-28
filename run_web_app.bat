@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8

echo ================================================================================
echo Jira Quality Checker Web Interface
echo ================================================================================
echo.

REM Check if Flask is installed
python -c "import flask" 2>nul
if errorlevel 1 (
    echo Installing Flask...
    pip install flask
)

echo Starting web server...
echo.
echo 🚀 Web interface will be available at:
echo    http://localhost:5000
echo.
echo 📋 Make sure your .env file is configured with:
echo    - JIRA_URL
echo    - JIRA_PERSONAL_ACCESS_TOKEN
echo.
echo Press Ctrl+C to stop the server
echo.

python web_app.py

pause
