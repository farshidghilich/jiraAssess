#!/usr/bin/env python3
"""
Enhanced Jira Data Center Authentication Troubleshooting Script
"""

import asyncio
import httpx
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from config import Config

console = Console()

async def test_jira_auth_detailed():
    """Detailed test of Jira Data Center authentication."""
    
    console.print(Panel.fit(
        "[bold blue]Jira Data Center Authentication Troubleshooting[/bold blue]\n"
        "Diagnosing authentication issues with your Jira instance",
        border_style="blue"
    ))
    
    try:
        # Initialize config
        config = Config()
        console.print(f"[green]✅ Configuration loaded successfully[/green]")
        console.print(f"[cyan]Jira URL: {config.JIRA_URL}[/cyan]")
        console.print(f"[cyan]Token length: {len(config.JIRA_PERSONAL_ACCESS_TOKEN)} characters[/cyan]")
        
        # Test 1: Basic connectivity
        console.print("\n[blue]Test 1: Basic connectivity...[/blue]")
        async with httpx.AsyncClient(timeout=30) as client:
            try:
                response = await client.get(config.JIRA_URL)
                console.print(f"[green]✅ Basic connectivity: HTTP {response.status_code}[/green]")
            except Exception as e:
                console.print(f"[red]❌ Basic connectivity failed: {e}[/red]")
                return False
        
        # Test 2: API endpoint accessibility
        console.print("\n[blue]Test 2: API endpoint accessibility...[/blue]")
        api_url = f"{config.JIRA_URL}/rest/api/3/project"
        headers = {
            'Authorization': f'Bearer {config.JIRA_PERSONAL_ACCESS_TOKEN}',
            'Content-Type': 'application/json'
        }
        
        async with httpx.AsyncClient(timeout=30, follow_redirects=False) as client:
            try:
                response = await client.get(api_url, headers=headers)
                console.print(f"[green]✅ API endpoint accessible: HTTP {response.status_code}[/green]")
                
                if response.status_code == 200:
                    projects = response.json()
                    console.print(f"[green]✅ Found {len(projects)} projects[/green]")
                    return True
                else:
                    console.print(f"[yellow]⚠️  Unexpected status code: {response.status_code}[/yellow]")
                    console.print(f"[yellow]Response: {response.text[:200]}...[/yellow]")
                    
            except httpx.HTTPStatusError as e:
                console.print(f"[red]❌ HTTP Error: {e.response.status_code}[/red]")
                console.print(f"[red]Response: {e.response.text[:200]}...[/red]")
                
                # Analyze the error
                if e.response.status_code == 401:
                    console.print("\n[yellow]🔍 Analysis: 401 Unauthorized[/yellow]")
                    console.print("Possible causes:")
                    console.print("• Personal Access Token is invalid or expired")
                    console.print("• Token doesn't have required permissions")
                    console.print("• Token format is incorrect")
                    
                elif e.response.status_code == 403:
                    console.print("\n[yellow]🔍 Analysis: 403 Forbidden[/yellow]")
                    console.print("Possible causes:")
                    console.print("• Token lacks required permissions")
                    console.print("• User account is disabled")
                    console.print("• IP restrictions")
                    
                elif e.response.status_code == 302:
                    console.print("\n[yellow]🔍 Analysis: 302 Redirect to Login[/yellow]")
                    console.print("Possible causes:")
                    console.print("• Personal Access Tokens not supported in this Jira version")
                    console.print("• Token is invalid or expired")
                    console.print("• Authentication method not configured properly")
                    
            except Exception as e:
                console.print(f"[red]❌ Request failed: {e}[/red]")
        
        # Test 3: Alternative authentication methods
        console.print("\n[blue]Test 3: Checking alternative authentication...[/blue]")
        
        # Test basic auth (if PAT doesn't work)
        console.print("[yellow]Note: If PAT doesn't work, you might need to use basic auth[/yellow]")
        console.print("This would require updating the application to support username/password")
        
        return False
        
    except Exception as e:
        console.print(f"[red]❌ Configuration error: {e}[/red]")
        return False

async def suggest_solutions():
    """Suggest solutions based on common issues."""
    
    console.print("\n" + "="*60)
    console.print("[bold yellow]SUGGESTED SOLUTIONS[/bold yellow]")
    console.print("="*60)
    
    solutions_table = Table(title="Common Solutions")
    solutions_table.add_column("Issue", style="red")
    solutions_table.add_column("Solution", style="green")
    
    solutions_table.add_row(
        "302 Redirect to Login",
        "• Check if your Jira version supports PATs\n• Verify token is valid and not expired\n• Ensure token has 'Read projects' permission"
    )
    
    solutions_table.add_row(
        "401 Unauthorized",
        "• Regenerate Personal Access Token\n• Check token permissions\n• Verify token format"
    )
    
    solutions_table.add_row(
        "403 Forbidden",
        "• Contact Jira admin for token permissions\n• Check user account status\n• Verify IP restrictions"
    )
    
    solutions_table.add_row(
        "PATs Not Supported",
        "• Check Jira Data Center version\n• Consider using basic auth instead\n• Contact Jira administrator"
    )
    
    console.print(solutions_table)
    
    console.print("\n[bold cyan]Next Steps:[/bold cyan]")
    console.print("1. Verify your Personal Access Token in Jira UI")
    console.print("2. Check token permissions (Read projects, Read issues, Read worklogs)")
    console.print("3. Test token expiration date")
    console.print("4. Contact your Jira administrator if issues persist")
    console.print("5. Consider using basic authentication if PATs aren't supported")

if __name__ == "__main__":
    success = asyncio.run(test_jira_auth_detailed())
    asyncio.run(suggest_solutions())
    
    if not success:
        console.print("\n[red]❌ Authentication test failed[/red]")
        console.print("[yellow]Please review the suggestions above and try again[/yellow]")
    else:
        console.print("\n[green]🎉 Authentication successful![/green]")
        console.print("You can now run the main application")
