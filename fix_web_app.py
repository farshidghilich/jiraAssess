#!/usr/bin/env python3
"""
Fix Web App - Check and setup environment
"""

import os
from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt

console = Console()


def check_env_file():
    """Check if .env file exists and is properly configured"""
    
    env_file = Path('.env')
    
    if not env_file.exists():
        console.print("[red]❌ .env file not found![/red]")
        
        # Check if template exists
        template_file = Path('env_example.txt')
        if template_file.exists():
            console.print("[yellow]📝 Creating .env from template...[/yellow]")
            
            # Copy template
            with open(template_file, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Create .env with your specific settings
            env_content = """# Jira Assessment Tool - Environment Configuration

# Jira Data Center Configuration
JIRA_URL=https://jira.bz91.ir/

# Authentication Method 1: Personal Access Token
JIRA_PERSONAL_ACCESS_TOKEN=MTUxMjg2MTI5MjQxOktHWMSDAZehPNrB9J19k6DN/SIH

# Optional: Adjust these settings if needed
MAX_RESULTS_PER_PAGE=100
REQUEST_TIMEOUT=30
"""
            
            with open('.env', 'w', encoding='utf-8') as f:
                f.write(env_content)
            
            console.print("[green]✅ .env file created with your Jira settings[/green]")
            return True
        else:
            console.print("[red]❌ Template file not found![/red]")
            return False
    
    else:
        console.print("[green]✅ .env file exists[/green]")
        
        # Check content
        with open('.env', 'r', encoding='utf-8') as f:
            content = f.read()
        
        if 'JIRA_URL=' in content and 'JIRA_PERSONAL_ACCESS_TOKEN=' in content:
            console.print("[green]✅ .env file looks properly configured[/green]")
            return True
        else:
            console.print("[yellow]⚠️ .env file exists but may not be properly configured[/yellow]")
            console.print("Please check that it contains:")
            console.print("  - JIRA_URL=https://jira.bz91.ir/")
            console.print("  - JIRA_PERSONAL_ACCESS_TOKEN=your_token")
            return False


def test_jira_connection():
    """Test connection to Jira"""
    
    console.print("\n[cyan]🔍 Testing Jira connection...[/cyan]")
    
    try:
        from config import Config
        from jira_client import JiraClient
        
        # Test config
        config = Config()
        config.validate(require_openai=False)
        
        console.print("[green]✅ Configuration loaded successfully[/green]")
        
        # Test connection
        import asyncio
        
        async def test_connection():
            client = JiraClient(require_openai=False)
            projects = await client.get_all_projects()
            return projects
        
        projects = asyncio.run(test_connection())
        
        if projects:
            console.print(f"[green]✅ Connected to Jira! Found {len(projects)} projects[/green]")
            for project in projects[:3]:  # Show first 3 projects
                console.print(f"  - {project.get('key', 'N/A')}: {project.get('name', 'N/A')}")
            if len(projects) > 3:
                console.print(f"  ... and {len(projects) - 3} more projects")
            return True
        else:
            console.print("[red]❌ Connected but no projects found[/red]")
            return False
            
    except Exception as e:
        console.print(f"[red]❌ Connection failed: {e}[/red]")
        return False


def check_dependencies():
    """Check if required packages are installed"""
    
    console.print("\n[cyan]📦 Checking dependencies...[/cyan]")
    
    required_packages = [
        'flask', 'flask-cors', 'httpx', 'rich', 'pydantic', 'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            console.print(f"[green]✅ {package}[/green]")
        except ImportError:
            console.print(f"[red]❌ {package}[/red]")
            missing_packages.append(package)
    
    if missing_packages:
        console.print(f"\n[yellow]⚠️ Missing packages: {', '.join(missing_packages)}[/yellow]")
        console.print("[yellow]Run: pip install -r requirements.txt[/yellow]")
        return False
    else:
        console.print("[green]✅ All dependencies installed[/green]")
        return True


def main():
    """Main diagnostic function"""
    
    console.print("\n" + "="*60)
    console.print("[bold blue]🔧 Jira Quality Checker - Web App Diagnostics[/bold blue]")
    console.print("="*60)
    
    # Check 1: Environment file
    env_ok = check_env_file()
    
    # Check 2: Dependencies
    deps_ok = check_dependencies()
    
    # Check 3: Jira connection (only if env is ok)
    if env_ok:
        jira_ok = test_jira_connection()
    else:
        jira_ok = False
    
    # Summary
    console.print("\n" + "="*60)
    console.print("[bold yellow]📋 Summary:[/bold yellow]")
    console.print(f"  Environment file: {'✅' if env_ok else '❌'}")
    console.print(f"  Dependencies: {'✅' if deps_ok else '❌'}")
    console.print(f"  Jira connection: {'✅' if jira_ok else '❌'}")
    
    if env_ok and deps_ok and jira_ok:
        console.print("\n[bold green]🎉 Everything looks good! You can now run:[/bold green]")
        console.print("[green]   python web_app.py[/green]")
        console.print("[green]   or[/green]")
        console.print("[green]   run_web_app.bat[/green]")
    else:
        console.print("\n[bold red]❌ Issues found. Please fix the above problems first.[/bold red]")
    
    console.print("="*60)


if __name__ == "__main__":
    main()
