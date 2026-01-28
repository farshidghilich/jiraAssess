# Enhanced Jira Quality Checker - PowerShell Version
$env:PYTHONIOENCODING = 'utf-8'

Write-Host "================================================================================" -ForegroundColor Blue
Write-Host "Enhanced Jira Quality Checker" -ForegroundColor Blue
Write-Host "================================================================================" -ForegroundColor Blue
Write-Host ""
Write-Host "Choose an option:" -ForegroundColor Yellow
Write-Host "1. Check single issue (with worklogs and comments)" -ForegroundColor White
Write-Host "2. Check user issues (DS project, Payam Saemi, limited to 5 issues)" -ForegroundColor White
Write-Host "3. Check user issues (DS project, all users, limited to 10 issues)" -ForegroundColor White
Write-Host "4. Custom parameters" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Enter your choice (1-4)"

switch ($choice) {
    "1" {
        $issue = Read-Host "Enter issue key (e.g., DS-980)"
        python enhanced_quality_check.py --issue $issue
    }
    "2" {
        python enhanced_quality_check.py --project DS --user "Payam Saemi" --limit 5
    }
    "3" {
        python enhanced_quality_check.py --project DS --limit 10
    }
    "4" {
        $project = Read-Host "Enter project key (or press Enter for all)"
        $user = Read-Host "Enter username (or press Enter for all)"
        $limit = Read-Host "Enter limit (or press Enter for no limit)"
        
        $params = @()
        if ($project) { $params += "--project", $project }
        if ($user) { $params += "--user", $user }
        if ($limit) { $params += "--limit", $limit }
        
        python enhanced_quality_check.py @params
    }
    default {
        Write-Host "Invalid choice!" -ForegroundColor Red
    }
}

Write-Host ""
Read-Host "Press Enter to continue"

