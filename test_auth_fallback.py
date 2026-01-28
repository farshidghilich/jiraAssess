#!/usr/bin/env python3
"""
Jira Data Center Authentication Test with Basic Auth Fallback
"""

import asyncio
import httpx
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import base64
import os
from dotenv import load_dotenv

load_dotenv()

console = Console()

async def test_basic_auth():
    """Test basic authentication as fallback."""
    
    console.print(Panel.fit(
        "[bold yellow]Basic Authentication Test[/bold yellow]\n"
        "Testing username/password authentication as fallback",
        border_style="yellow"
    ))
    
    # Get credentials from environment or prompt
    username = os.getenv('JIRA_USERNAME')
    password = os.getenv('JIRA_PASSWORD')
    jira_url = os.getenv('JIRA_URL')
    
    if not username or not password:
        console.print("[red]❌ JIRA_USERNAME and JIRA_PASSWORD not found in environment[/red]")
        console.print("[yellow]Add these to your .env file:[/yellow]")
        console.print("JIRA_USERNAME=your-username")
        console.print("JIRA_PASSWORD=your-password")
        return False
    
    # Test basic auth
    api_url = f"{jira_url}/rest/api/3/project"
    auth_string = f"{username}:{password}"
    auth_bytes = auth_string.encode('ascii')
    auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
    
    headers = {
        'Authorization': f'Basic {auth_b64}',
        'Content-Type': 'application/json'
    }
    
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(api_url, headers=headers)
            
            if response.status_code == 200:
                projects = response.json()
                console.print(f"[green]✅ Basic auth successful! Found {len(projects)} projects[/green]")
                
                # Show first few projects
                for i, project in enumerate(projects[:3]):
                    console.print(f"  {i+1}. {project['name']} ({project['key']})")
                
                return True
            else:
                console.print(f"[red]❌ Basic auth failed: HTTP {response.status_code}[/red]")
                console.print(f"[red]Response: {response.text[:200]}...[/red]")
                return False
                
    except Exception as e:
        console.print(f"[red]❌ Basic auth test failed: {e}[/red]")
        return False

async def main():
    """Main troubleshooting function."""
    
    console.print(Panel.fit(
        "[bold blue]Jira Data Center Authentication Troubleshooting[/bold blue]\n"
        "Testing both PAT and Basic Auth methods",
        border_style="blue"
    ))
    
    # Test 1: Personal Access Token
    console.print("\n[blue]Testing Personal Access Token...[/blue]")
    try:
        from config import Config
        config = Config()
        
        api_url = f"{config.JIRA_URL}/rest/api/3/project"
        headers = {
            'Authorization': f'Bearer {config.JIRA_PERSONAL_ACCESS_TOKEN}',
            'Content-Type': 'application/json'
        }
        
        async with httpx.AsyncClient(timeout=30, follow_redirects=False) as client:
            response = await client.get(api_url, headers=headers)
            
            if response.status_code == 200:
                projects = response.json()
                console.print(f"[green]✅ PAT authentication successful! Found {len(projects)} projects[/green]")
                return True
            else:
                console.print(f"[yellow]⚠️  PAT failed: HTTP {response.status_code}[/yellow]")
                if response.status_code == 302:
                    console.print("[yellow]Redirected to login - PAT might not be supported[/yellow]")
                
    except Exception as e:
        console.print(f"[red]❌ PAT test failed: {e}[/red]")
    
    # Test 2: Basic Authentication
    console.print("\n[blue]Testing Basic Authentication...[/blue]")
    basic_auth_success = await test_basic_auth()
    
    if basic_auth_success:
        console.print("\n[green]🎉 Basic authentication works![/green]")
        console.print("[yellow]You can use username/password authentication instead of PAT[/yellow]")
        console.print("\n[bold cyan]To use basic auth, update your .env file:[/bold cyan]")
        console.print("JIRA_USERNAME=your-username")
        console.print("JIRA_PASSWORD=your-password")
        console.print("# Remove or comment out JIRA_PERSONAL_ACCESS_TOKEN")
        
        return True
    else:
        console.print("\n[red]❌ Both authentication methods failed[/red]")
        console.print("[yellow]Please check your credentials and Jira configuration[/yellow]")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    
    if not success:
        console.print("\n[bold red]TROUBLESHOOTING RECOMMENDATIONS:[/bold red]")
        console.print("1. Verify your Jira Data Center version supports Personal Access Tokens")
        console.print("2. Check if your Jira instance requires different authentication")
        console.print("3. Contact your Jira administrator for API access permissions")
        console.print("4. Consider using basic authentication if PATs aren't supported")
