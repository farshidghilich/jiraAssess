#!/usr/bin/env python3
"""
Jira Authentication Setup Helper
"""

import os
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

console = Console()

def setup_authentication():
    """Interactive setup for Jira authentication."""
    
    console.print(Panel.fit(
        "[bold blue]Jira Data Center Authentication Setup[/bold blue]\n"
        "Let's configure your authentication method",
        border_style="blue"
    ))
    
    # Check current .env file
    env_file = ".env"
    if os.path.exists(env_file):
        console.print(f"[green]Found existing .env file[/green]")
        
        # Read current configuration
        with open(env_file, 'r') as f:
            content = f.read()
        
        has_pat = 'JIRA_PERSONAL_ACCESS_TOKEN=' in content and not content.split('JIRA_PERSONAL_ACCESS_TOKEN=')[1].split('\n')[0].strip() == ''
        has_basic = 'JIRA_USERNAME=' in content and 'JIRA_PASSWORD=' in content
        
        if has_pat:
            console.print("[green]✅ Personal Access Token configured[/green]")
        if has_basic:
            console.print("[green]✅ Basic authentication configured[/green]")
            
        if not has_pat and not has_basic:
            console.print("[yellow]⚠️  No authentication method configured[/yellow]")
    else:
        console.print("[yellow]⚠️  No .env file found[/yellow]")
    
    console.print("\n[bold cyan]Authentication Options:[/bold cyan]")
    console.print("1. Personal Access Token (recommended if supported)")
    console.print("2. Basic Authentication (username/password)")
    
    choice = Prompt.ask("Which authentication method would you like to use?", choices=["1", "2"], default="2")
    
    if choice == "1":
        setup_pat()
    else:
        setup_basic_auth()

def setup_pat():
    """Setup Personal Access Token authentication."""
    
    console.print("\n[bold blue]Personal Access Token Setup[/bold blue]")
    console.print("1. Log into your Jira instance")
    console.print("2. Go to Profile → Personal Access Tokens")
    console.print("3. Create a new token with these permissions:")
    console.print("   • Read projects")
    console.print("   • Read issues") 
    console.print("   • Read worklogs")
    console.print("   • Read comments")
    
    token = Prompt.ask("Enter your Personal Access Token", password=True)
    
    if token:
        update_env_file({
            'JIRA_PERSONAL_ACCESS_TOKEN': token
        })
        console.print("[green]✅ Personal Access Token configured[/green]")
        
        # Test the configuration
        test_auth = Confirm.ask("Would you like to test the authentication now?")
        if test_auth:
            test_authentication()

def setup_basic_auth():
    """Setup basic authentication."""
    
    console.print("\n[bold blue]Basic Authentication Setup[/bold blue]")
    console.print("Enter your Jira username and password")
    
    username = Prompt.ask("Jira Username")
    password = Prompt.ask("Jira Password", password=True)
    
    if username and password:
        update_env_file({
            'JIRA_USERNAME': username,
            'JIRA_PASSWORD': password
        })
        console.print("[green]✅ Basic authentication configured[/green]")
        
        # Test the configuration
        test_auth = Confirm.ask("Would you like to test the authentication now?")
        if test_auth:
            test_authentication()

def update_env_file(updates):
    """Update the .env file with new values."""
    
    env_file = ".env"
    
    # Read existing content
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            lines = f.readlines()
    else:
        lines = []
    
    # Update or add new values
    for key, value in updates.items():
        found = False
        for i, line in enumerate(lines):
            if line.startswith(f"{key}="):
                lines[i] = f"{key}={value}\n"
                found = True
                break
        
        if not found:
            lines.append(f"{key}={value}\n")
    
    # Write back to file
    with open(env_file, 'w') as f:
        f.writelines(lines)
    
    console.print(f"[green]Updated .env file[/green]")

def test_authentication():
    """Test the authentication configuration."""
    
    console.print("\n[bold blue]Testing Authentication...[/bold blue]")
    
    try:
        # Import and test
        from test_auth import test_jira_auth
        import asyncio
        
        success = asyncio.run(test_jira_auth())
        
        if success:
            console.print("\n[green]🎉 Authentication successful![/green]")
            console.print("You can now run the main application:")
            console.print("python main.py --timesheet sample_timesheet.xlsx --export-csv")
        else:
            console.print("\n[red]❌ Authentication failed[/red]")
            console.print("Please check your credentials and try again")
            
    except Exception as e:
        console.print(f"[red]❌ Test failed: {e}[/red]")

if __name__ == "__main__":
    setup_authentication()
