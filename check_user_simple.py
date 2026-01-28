#!/usr/bin/env python3
"""
Check task quality for a specific user - Simple CLI version
Usage: python check_user_simple.py [--project PROJECT] [--sprint SPRINT_ID] --user USERNAME
"""

import asyncio
import argparse
from config import Config
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender
from jira_client import JiraClient
from rich.console import Console
from rich.table import Table
import httpx

console = Console()


async def get_user_issues(project_key=None, sprint_id=None, username=None):
    """Get issues for a user with specific filters"""
    config = Config()
    
    base_url = f"{config.JIRA_URL}/rest/api/2"
    headers = {
        'Authorization': f'Bearer {config.JIRA_PERSONAL_ACCESS_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    # Build JQL
    jql_parts = []
    
    if project_key:
        jql_parts.append(f"project = {project_key}")
    
    if sprint_id:
        jql_parts.append(f"sprint = {sprint_id}")
    
    if username:
        jql_parts.append(f'assignee = "{username}"')
    
    jql = " AND ".join(jql_parts) if jql_parts else "order by created DESC"
    
    console.print(f"[blue]JQL Query: {jql}[/blue]")
    
    try:
        async with httpx.AsyncClient(timeout=30, verify=False) as client:
            response = await client.get(
                f"{base_url}/search",
                headers=headers,
                params={
                    "jql": jql,
                    "maxResults": 1000,
                    "fields": "key,summary,assignee,status,priority"
                }
            )
            
            if response.status_code == 200:
                issues = response.json().get('issues', [])
                return [issue['key'] for issue in issues]
            else:
                console.print(f"[red]Error: {response.status_code} - {response.text}[/red]")
                return []
                
    except Exception as e:
        console.print(f"[red]Error fetching issues: {e}[/red]")
        return []


async def main():
    """Main execution"""
    
    parser = argparse.ArgumentParser(description='Check Jira task quality for a specific user')
    parser.add_argument('--project', '-p', help='Project key (e.g., PLT)')
    parser.add_argument('--sprint', '-s', type=int, help='Sprint ID')
    parser.add_argument('--user', '-u', required=True, help='Username (required)')
    parser.add_argument('--limit', '-l', type=int, help='Limit number of issues to process')
    parser.add_argument('--save', action='store_true', help='Save reports automatically')
    
    args = parser.parse_args()
    
    console.print("\n" + "="*80)
    console.print("[bold blue]Check Task Quality for a Specific User[/bold blue]")
    console.print("="*80 + "\n")
    
    # Display filters
    console.print("[cyan]Filters:[/cyan]")
    if args.project:
        console.print(f"  Project: {args.project}")
    if args.sprint:
        console.print(f"  Sprint: {args.sprint}")
    console.print(f"  User: {args.user}")
    console.print()
    
    # Fetch issues
    console.print("[blue]Fetching issues...[/blue]")
    
    issue_keys = await get_user_issues(args.project, args.sprint, args.user)
    
    if not issue_keys:
        console.print("[red]No issues found![/red]")
        console.print("\n[yellow]Tips:[/yellow]")
        console.print("  - Make sure you're connected to VPN")
        console.print("  - Check if the username is correct")
        console.print("  - Try without project/sprint filters")
        return
    
    # Apply limit if specified
    if args.limit and args.limit > 0:
        issue_keys = issue_keys[:args.limit]
        console.print(f"[yellow]Limited to first {args.limit} issues[/yellow]")
    
    console.print(f"[green]Found {len(issue_keys)} issues[/green]")
    
    # Check quality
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
                status = "[green]OK[/green]" if result.quality_score >= 70 else "[yellow]WARN[/yellow]" if result.quality_score >= 50 else "[red]FAIL[/red]"
                console.print(f"  {status} {issue_key}: {result.quality_score:.0f}%")
        
        if i + batch_size < len(issue_keys):
            await asyncio.sleep(0.5)
    
    if not quality_checks:
        console.print("[red]No issues were checked![/red]")
        return
    
    # Generate report
    console.print("\n[blue]Generating report...[/blue]")
    
    user_reports = checker.generate_user_reports(quality_checks)
    
    if not user_reports:
        console.print("[red]No report generated![/red]")
        return
    
    sender = ReportSender()
    
    # Display summary
    console.print("\n" + "="*80)
    console.print("[bold cyan]SUMMARY[/bold cyan]")
    console.print("="*80)
    
    for report in user_reports:
        console.print(f"\n[bold]User: {report.username}[/bold]")
        console.print(f"Total Issues: {report.total_issues}")
        console.print(f"Issues with Problems: {report.issues_with_problems}")
        console.print(f"Overall Quality Score: {report.overall_quality_score:.1f}%")
        
        if report.issues_with_problems > 0:
            console.print(f"\n[yellow]Issues needing attention:[/yellow]")
            
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Issue", style="cyan", no_wrap=True)
            table.add_column("Summary", style="white", max_width=40)
            table.add_column("Score", justify="center", style="yellow")
            table.add_column("Problems", style="red", max_width=50)
            
            for issue in report.quality_issues:
                problems = ", ".join(issue.missing_fields)
                table.add_row(
                    issue.issue_key,
                    issue.issue_summary,
                    f"{issue.quality_score:.0f}%",
                    problems
                )
            
            console.print(table)
    
    # Save reports
    if args.save:
        console.print("\n[blue]Saving reports...[/blue]")
        csv_file = sender.export_to_csv(user_reports)
        json_file = sender.export_to_json(user_reports)
        text_files = sender.save_all_reports(user_reports)
        
        console.print("\n" + "="*80)
        console.print("[bold green]Reports saved successfully![/bold green]")
        console.print(f"[green]CSV file: {csv_file}[/green]")
        console.print(f"[green]JSON file: {json_file}[/green]")
        console.print(f"[green]{len(text_files)} text reports saved[/green]")
        console.print("="*80)
    else:
        console.print("\n[yellow]Reports not saved. Use --save flag to save reports.[/yellow]")


if __name__ == "__main__":
    asyncio.run(main())

