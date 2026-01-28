#!/usr/bin/env python3
"""Simple test for fixed version"""

import asyncio
from rich.console import Console
from check_user_tasks import get_user_issues
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

console = Console(force_terminal=True, legacy_windows=False)


async def main():
    """Test with hardcoded values"""
    
    console.print("\n[bold cyan]Simple Enhanced Test[/bold cyan]\n")
    
    # Hardcoded values
    project_key = "DS"
    username = "Payam Saemi"
    limit = 3
    
    console.print(f"[yellow]Project:[/yellow] {project_key}")
    console.print(f"[yellow]User:[/yellow] {username}")
    console.print(f"[yellow]Limit:[/yellow] {limit}\n")
    
    # Get issues
    console.print("[cyan]Fetching issues...[/cyan]")
    issue_keys = await get_user_issues(project_key, None, username)
    
    if not issue_keys:
        console.print("[red]No issues found![/red]")
        return
    
    # Apply limit
    issue_keys = issue_keys[:limit]
    console.print(f"[green]Found {len(issue_keys)} issues[/green]\n")
    
    # Check quality with enhanced data
    console.print("[cyan]Checking quality with worklogs and comments...[/cyan]")
    checker = IssueQualityChecker()
    
    quality_checks = []
    for issue_key in issue_keys:
        console.print(f"  Processing {issue_key}...")
        result = await checker.check_issue_quality(issue_key)
        if result:
            quality_checks.append(result)
            console.print(f"    ✓ Score: {result.quality_score:.0f}%, Time: {result.total_time_spent_formatted}, Worklogs: {len(result.worklogs)}, Comments: {len(result.comments)}")
    
    if not quality_checks:
        console.print("[red]No issues processed![/red]")
        return
    
    # Generate report
    console.print(f"\n[cyan]Generating enhanced report...[/cyan]")
    user_reports = checker.generate_user_reports(quality_checks)
    
    if user_reports:
        sender = ReportSender()
        for report in user_reports:
            sender.display_user_report(report)
        
        # Save reports
        csv_file = sender.export_to_csv(user_reports)
        console.print(f"\n[green]Report saved: {csv_file}[/green]")
    
    console.print(f"\n[green]Done! Processed {len(quality_checks)} issues[/green]")


if __name__ == "__main__":
    asyncio.run(main())
