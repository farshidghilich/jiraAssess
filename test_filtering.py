#!/usr/bin/env python3
"""
Test script to demonstrate filtering functionality
"""

import asyncio
from rich.console import Console
from rich.panel import Panel
from jira_client import JiraClient
from config import Config

console = Console()

async def test_filtering():
    """Test the filtering functionality."""
    
    console.print(Panel.fit(
        "[bold blue]Jira Data Center Filtering Test[/bold blue]\n"
        "Testing project and date filtering",
        border_style="blue"
    ))
    
    # Show current configuration
    config = Config()
    project_filter = config.get_project_filter()
    start_date, end_date = config.get_date_filter()
    
    console.print(f"[cyan]Jira URL: {config.JIRA_URL}[/cyan]")
    console.print(f"[cyan]Project filter: {project_filter or 'All projects'}[/cyan]")
    console.print(f"[cyan]Date filter: {start_date.strftime('%Y-%m-%d') if start_date else 'No start date'} to {end_date.strftime('%Y-%m-%d') if end_date else 'No end date'}[/cyan]")
    
    try:
        client = JiraClient()
        
        # Test project filtering
        console.print("\n[blue]Testing project filtering...[/blue]")
        projects = await client.get_all_projects()
        
        if projects:
            console.print(f"[green]✅ Found {len(projects)} projects[/green]")
            for project in projects:
                console.print(f"  - {project['name']} ({project['key']})")
        else:
            console.print("[yellow]⚠️  No projects found (check your filters)[/yellow]")
        
        # Test issue fetching with filters
        if projects:
            console.print("\n[blue]Testing issue fetching with filters...[/blue]")
            total_issues = 0
            
            for project in projects[:2]:  # Test first 2 projects
                project_key = project['key']
                issues = await client.get_issues_for_project(project_key)
                console.print(f"  {project_key}: {len(issues)} issues")
                total_issues += len(issues)
            
            console.print(f"[green]Total issues found: {total_issues}[/green]")
            
            # Test worklog and comment fetching
            if total_issues > 0:
                console.print("\n[blue]Testing worklog and comment fetching...[/blue]")
                
                # Get first project with issues
                for project in projects:
                    issues = await client.get_issues_for_project(project['key'])
                    if issues:
                        issue_key = issues[0]['key']
                        console.print(f"  Testing issue: {issue_key}")
                        
                        worklogs = await client.get_worklogs_for_issue(issue_key)
                        comments = await client.get_comments_for_issue(issue_key)
                        
                        console.print(f"    Worklogs: {len(worklogs)}")
                        console.print(f"    Comments: {len(comments)}")
                        break
        
    except Exception as e:
        console.print(f"[red]❌ Test failed: {e}[/red]")
        return False
    
    return True

if __name__ == "__main__":
    success = asyncio.run(test_filtering())
    
    if success:
        console.print("\n[green]🎉 Filtering test completed successfully![/green]")
        console.print("\n[bold cyan]To use filtering, add these to your .env file:[/bold cyan]")
        console.print("# PROJECT_KEYS=DT,CDO,DS")
        console.print("# START_DATE=2024-01-01")
        console.print("# END_DATE=2024-12-31")
    else:
        console.print("\n[red]❌ Filtering test failed[/red]")
