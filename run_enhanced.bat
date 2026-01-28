@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8

echo ================================================================================
echo Enhanced Jira Quality Checker
echo ================================================================================
echo.
echo Choose an option:
echo 1. Check single issue (with worklogs and comments)
echo 2. Check user issues (DS project, Payam Saemi, limited to 5 issues)
echo 3. Check user issues (DS project, all users, limited to 10 issues)
echo 4. Custom parameters
echo.

set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" (
    set /p issue="Enter issue key (e.g., DS-980): "
    python enhanced_quality_check.py --issue %issue%
) else if "%choice%"=="2" (
    python enhanced_quality_check.py --project DS --user "Payam Saemi" --limit 5
) else if "%choice%"=="3" (
    python enhanced_quality_check.py --project DS --limit 10
) else if "%choice%"=="4" (
    set /p project="Enter project key (or press Enter for all): "
    set /p user="Enter username (or press Enter for all): "
    set /p limit="Enter limit (or press Enter for no limit): "
    
    set params=
    if not "%project%"=="" set params=%params% --project %project%
    if not "%user%"=="" set params=%params% --user "%user%"
    if not "%limit%"=="" set params=%params% --limit %limit%
    
    python enhanced_quality_check.py %params%
) else (
    echo Invalid choice!
)

echo.
pause
