#!/usr/bin/env python3
"""
Check task quality for a specific user - PowerShell Compatible Version
"""

import asyncio
import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from check_user_tasks import get_projects, get_sprints, get_users_in_project, get_user_issues
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

console = Console(force_terminal=True, legacy_windows=False)


def safe_input(prompt: str, default: str = "") -> str:
    """Safe input function that works in PowerShell."""
    try:
        console.print(f"[cyan]{prompt}[/cyan]", end="")
        if default:
            console.print(f" [dim](default: {default})[/dim]", end="")
        console.print(": ", end="")
        
        result = input().strip()
        return result if result else default
    except (EOFError, KeyboardInterrupt):
        console.print(f"\n[yellow]Using default: {default}[/yellow]")
        return default


async def main():
    """Main execution"""
    console.print("\n" + "="*80)
    console.print("[bold blue]Check Task Quality for a Specific User[/bold blue]")
    console.print("="*80 + "\n")
    
    # 1. Select Project (optional)
    project_key = None
    
    console.print("[cyan]1. Select Project (Press Enter to skip):[/cyan]")
    
    projects = await get_projects()
    
    if projects:
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("#", style="cyan", width=5)
        table.add_column("Project Key", style="yellow")
        table.add_column("Project Name", style="white")
        
        for idx, project in enumerate(projects, 1):
            table.add_row(
                str(idx),
                project.get('key', 'N/A'),
                project.get('name', 'N/A')
            )
        
        console.print(table)
        
        choice = safe_input("Project number (or Enter for all projects)", "")
        
        if choice and choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(projects):
                project_key = projects[idx]['key']
                console.print(f"[green]Selected project: {project_key}[/green]")
    else:
        console.print("[yellow]No projects found or enter project name manually:[/yellow]")
        project_key = safe_input("Project name (or Enter to skip)", "")
        if not project_key:
            project_key = None
    
    # 2. Select Sprint (optional)
    sprint_id = None
    
    if project_key:
        console.print("\n[cyan]2. Select Sprint (Press Enter to skip):[/cyan]")
        
        sprints = await get_sprints(project_key)
        
        if sprints:
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("#", style="cyan", width=5)
            table.add_column("ID", style="yellow")
            table.add_column("Sprint Name", style="white")
            table.add_column("Status", style="green")
            
            # Show sprints with highlighting for active ones
            for idx, sprint in enumerate(sprints[:30], 1):  # Show up to 30 sprints
                state = sprint.get('state', 'N/A')
                sprint_name = sprint.get('name', 'N/A')
                
                # Highlight active sprint
                if state == 'active':
                    sprint_name = f"[bold green]>>> {sprint_name} <<<[/bold green]"
                    state = "[bold green]ACTIVE[/bold green]"
                elif state == 'future':
                    state = "[blue]FUTURE[/blue]"
                else:
                    state = "[dim]closed[/dim]"
                
                table.add_row(
                    str(idx),
                    str(sprint.get('id', 'N/A')),
                    sprint_name,
                    state
                )
            
            console.print(table)
            
            choice = safe_input("Sprint number (or Enter for all sprints)", "")
            
            if choice and choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(sprints):
                    sprint_id = sprints[idx]['id']
                    console.print(f"[green]Selected sprint: {sprints[idx]['name']} (ID: {sprint_id})[/green]")
        else:
            console.print("[yellow]No sprints found[/yellow]")
    
    # 3. Select User
    console.print("\n[cyan]3. Select User:[/cyan]")
    
    username = None
    
    if project_key:
        users = await get_users_in_project(project_key)
        
        if users:
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("#", style="cyan", width=5)
            table.add_column("Username", style="white")
            table.add_column("Email", style="blue")
            
            # users is a dict: {username: email}
            users_list = list(users.items())[:50]  # Limit to 50 users
            for idx, (user_name, user_email) in enumerate(users_list, 1):
                table.add_row(
                    str(idx),
                    user_name,
                    user_email or 'N/A'
                )
            
            console.print(table)
            
            choice = safe_input("User number (or enter username manually)", "")
            
            if choice and choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(users_list):
                    username = users_list[idx][0]  # Get username from tuple
                    console.print(f"[green]Selected user: {username}[/green]")
            elif choice:
                username = choice
                console.print(f"[green]Manual username: {username}[/green]")
        else:
            console.print("[yellow]No users found in project[/yellow]")
    
    if not username:
        username = safe_input("Enter username", "")
    
    if not username:
        console.print("[red]Username is required![/red]")
        return
    
    console.print(f"[green]Selected user: {username}[/green]")
    
    # Ask for limit
    limit_str = safe_input("Limit number of issues (or Enter for no limit)", "")
    limit = None
    if limit_str and limit_str.isdigit():
        limit = int(limit_str)
        console.print(f"[yellow]Will process maximum {limit} issues[/yellow]")
    
    # 4. Fetch Issues
    console.print("\n[blue]Fetching issues...[/blue]")
    
    issue_keys = await get_user_issues(project_key, sprint_id, username)
    
    if not issue_keys:
        console.print("[red]No issues found![/red]")
        return
    
    # Apply limit if specified
    if limit and limit > 0:
        issue_keys = issue_keys[:limit]
        console.print(f"[yellow]Limited to first {limit} issues[/yellow]")
    
    console.print(f"[green]Found {len(issue_keys)} issues[/green]")
    
    # 5. Check Quality
    console.print("\n[blue]Checking task quality...[/blue]")
    
    checker = IssueQualityChecker()
    quality_checks = []
    
    batch_size = 20
    for i in range(0, len(issue_keys), batch_size):
        batch = issue_keys[i:i + batch_size]
        
        console.print(f"[yellow]Processing batch {i//batch_size + 1}/{(len(issue_keys)-1)//batch_size + 1}...[/yellow]")
        
        tasks = [checker.check_issue_quality(key) for key in batch]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for issue_key, result in zip(batch, results):
            if isinstance(result, Exception):
                console.print(f"  [red]X[/red] {issue_key}: Error - {result}")
            elif result:
                quality_checks.append(result)
                score_color = "green" if result.quality_score == 100 else "yellow" if result.quality_score >= 70 else "red"
                console.print(f"  [{score_color}]OK[/{score_color}] {issue_key}: {result.quality_score:.0f}% | Time: {result.total_time_spent_formatted} | Logs: {len(result.worklogs)} | Comments: {len(result.comments)}")
        
        if i + batch_size < len(issue_keys):
            await asyncio.sleep(0.5)
    
    if not quality_checks:
        console.print("[red]No issues were checked![/red]")
        return
    
    # 6. Generate Report
    console.print("\n[blue]Generating report...[/blue]")
    
    user_reports = checker.generate_user_reports(quality_checks)
    
    if not user_reports:
        console.print("[red]No report generated![/red]")
        return
    
    sender = ReportSender()
    
    # Display report
    for report in user_reports:
        sender.display_user_report(report)
    
    # Ask if user wants detailed view
    if len(quality_checks) <= 20:  # Only for reasonable number of issues
        try:
            show_details = safe_input("Show detailed view of any issue? (y/n)", "n")
            if show_details.lower() in ['y', 'yes']:
                console.print(f"\n[yellow]Available issues:[/yellow]")
                for i, check in enumerate(quality_checks, 1):
                    status_icon = "✓" if check.quality_score == 100 else "⚠" if check.quality_score >= 70 else "✗"
                    console.print(f"  {i:2d}. {status_icon} {check.issue_key} - {check.quality_score:.0f}% - {check.total_time_spent_formatted}")
                
                choice = safe_input(f"Enter issue number (1-{len(quality_checks)})", "")
                if choice and choice.isdigit():
                    idx = int(choice) - 1
                    if 0 <= idx < len(quality_checks):
                        sender.display_issue_details(quality_checks[idx])
        except:
            pass
    
    # Save report
    save_reports = safe_input("Save reports? (y/n)", "y")
    if save_reports.lower() in ['y', 'yes']:
        csv_file = sender.export_to_csv(user_reports)
        
        # Save detailed JSON
        import json
        from datetime import datetime
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        json_file = f"reports/enhanced_quality_report_{timestamp}.json"
        
        enhanced_data = {
            "metadata": {
                "timestamp": timestamp,
                "project": project_key,
                "sprint": sprint_id,
                "user": username,
                "total_issues": len(quality_checks),
                "issues_with_problems": len([c for c in quality_checks if c.quality_score < 100])
            },
            "user_reports": [report.model_dump() for report in user_reports],
            "detailed_issues": [check.model_dump() for check in quality_checks]
        }
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(enhanced_data, f, indent=2, ensure_ascii=False, default=str)
        
        console.print(f"\n[green]Reports saved:[/green]")
        console.print(f"  - CSV: {csv_file}")
        console.print(f"  - JSON (detailed): {json_file}")
    
    console.print(f"\n[green]Done! Processed {len(quality_checks)} issues for {username}[/green]")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()
