#!/usr/bin/env python3
"""
Test script to verify Jira Data Center authentication
"""

import asyncio
from rich.console import Console
from rich.panel import Panel
from jira_client import JiraClient

console = Console()

async def test_jira_auth():
    """Test Jira authentication and display basic info."""
    
    console.print(Panel.fit(
        "[bold blue]Jira Data Center Authentication Test[/bold blue]\n"
        "Testing connection to your Jira Data Center instance",
        border_style="blue"
    ))
    
    try:
        # Initialize client
        console.print("[green]Initializing Jira client...[/green]")
        client = JiraClient()
        
        # Test basic connection
        console.print("[green]Testing connection...[/green]")
        projects = await client.get_all_projects()
        
        if projects:
            console.print(f"[green]✅ Authentication successful![/green]")
            console.print(f"[green]Found {len(projects)} projects[/green]")
            
            # Display first few projects
            console.print("\n[blue]Sample Projects:[/blue]")
            for i, project in enumerate(projects[:5]):
                console.print(f"  {i+1}. {project['name']} ({project['key']})")
            
            if len(projects) > 5:
                console.print(f"  ... and {len(projects) - 5} more projects")
                
        else:
            console.print("[yellow]⚠️  Authentication successful but no projects found[/yellow]")
            
    except Exception as e:
        console.print(f"[red]❌ Authentication failed: {e}[/red]")
        console.print("\n[yellow]Troubleshooting tips:[/yellow]")
        console.print("1. Check your .env file configuration")
        console.print("2. Verify JIRA_URL is correct")
        console.print("3. Verify JIRA_PERSONAL_ACCESS_TOKEN is valid")
        console.print("4. Check token permissions and expiration")
        console.print("5. Ensure your Jira instance supports Personal Access Tokens")
        
        return False
    
    return True

if __name__ == "__main__":
    success = asyncio.run(test_jira_auth())
    if success:
        console.print("\n[green]🎉 Ready to run the main application![/green]")
        console.print("Run: python main.py --timesheet sample_timesheet.xlsx")
    else:
        console.print("\n[red]❌ Please fix authentication issues before proceeding[/red]")
