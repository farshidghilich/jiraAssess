#!/usr/bin/env python3
"""
Simple test script for Issue Quality Checker
اسکریپت تست ساده برای بررسی کیفیت تسک‌ها
"""

import asyncio
import sys

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import os
    os.system('chcp 65001 > nul')

from rich.console import Console
from rich.panel import Panel

console = Console()


async def test_connection():
    """Test connection to Jira."""
    
    console.print(Panel.fit(
        "[bold blue]Test Jira Connection[/bold blue]",
        border_style="blue"
    ))
    
    try:
        from config import Config
        from jira_client import JiraClient
        
        console.print("[yellow]Initializing Jira client...[/yellow]")
        
        config = Config()
        config.validate(require_openai=False)
        
        client = JiraClient(require_openai=False)
        
        console.print(f"[green]Connected to: {config.JIRA_URL}[/green]")
        
        # Test fetching projects
        console.print("\n[yellow]Fetching projects...[/yellow]")
        projects = await client.get_all_projects()
        
        console.print(f"[green]Found {len(projects)} projects:[/green]")
        for project in projects[:5]:  # Show first 5
            console.print(f"  - {project['key']}: {project['name']}")
        
        if len(projects) > 5:
            console.print(f"  ... and {len(projects) - 5} more")
        
        console.print("\n[bold green]Connection test successful![/bold green]")
        return True
        
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        import traceback
        console.print(f"[red]{traceback.format_exc()}[/red]")
        return False


async def test_quality_check():
    """Test quality checking on a few issues."""
    
    console.print("\n" + "="*60)
    console.print(Panel.fit(
        "[bold blue]Test Issue Quality Checker[/bold blue]",
        border_style="blue"
    ))
    
    try:
        from issue_quality_checker import IssueQualityChecker
        
        console.print("[yellow]Initializing quality checker...[/yellow]")
        checker = IssueQualityChecker()
        
        # Get first few issues
        console.print("[yellow]Fetching issues...[/yellow]")
        issues = await checker.jira_client.get_all_issues()
        
        if not issues:
            console.print("[red]No issues found![/red]")
            return False
        
        console.print(f"[green]Found {len(issues)} issues[/green]")
        
        # Check first 3 issues
        test_count = min(3, len(issues))
        console.print(f"\n[yellow]Testing quality check on first {test_count} issues...[/yellow]")
        
        for i, issue in enumerate(issues[:test_count], 1):
            issue_key = issue['key']
            console.print(f"\n[cyan]{i}. Checking {issue_key}...[/cyan]")
            
            quality_check = await checker.check_issue_quality(issue_key)
            
            if quality_check:
                console.print(f"   Quality Score: {quality_check.quality_score:.0f}%")
                console.print(f"   Has Description: {quality_check.has_description}")
                console.print(f"   Has DoD: {quality_check.has_dod}")
                console.print(f"   Has Reviewer: {quality_check.has_reviewer}")
                
                if quality_check.issues_found:
                    console.print(f"   Issues: {len(quality_check.issues_found)}")
                    for issue_text in quality_check.issues_found:
                        console.print(f"     - {issue_text}")
        
        console.print("\n[bold green]Quality check test successful![/bold green]")
        return True
        
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        import traceback
        console.print(f"[red]{traceback.format_exc()}[/red]")
        return False


async def main():
    """Run all tests."""
    
    console.print("[bold]Jira Issue Quality Checker - Test Suite[/bold]\n")
    
    # Test 1: Connection
    success1 = await test_connection()
    
    if not success1:
        console.print("\n[red]Connection test failed. Please check your .env file.[/red]")
        return
    
    # Test 2: Quality Check
    success2 = await test_quality_check()
    
    # Summary
    console.print("\n" + "="*60)
    console.print("[bold]Test Summary:[/bold]")
    console.print(f"  Connection Test: {'[green]PASS[/green]' if success1 else '[red]FAIL[/red]'}")
    console.print(f"  Quality Check Test: {'[green]PASS[/green]' if success2 else '[red]FAIL[/red]'}")
    
    if success1 and success2:
        console.print("\n[bold green]All tests passed! You can now run:[/bold green]")
        console.print("[yellow]python check_issues.py[/yellow]")
    else:
        console.print("\n[bold red]Some tests failed. Please check the errors above.[/bold red]")


if __name__ == "__main__":
    asyncio.run(main())

