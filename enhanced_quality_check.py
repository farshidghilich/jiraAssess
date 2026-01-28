#!/usr/bin/env python3
"""
Enhanced Jira Quality Checker
- Complete issue analysis with worklogs and comments
- All issues reporting (with and without problems)
- Time tracking and detailed reports
"""

import asyncio
import sys
import argparse
from rich.console import Console
from rich.prompt import Prompt, Confirm
from check_user_tasks import get_user_issues, get_projects, get_sprints
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

console = Console(force_terminal=True, legacy_windows=False)


async def enhanced_user_report(project_key: str = None, sprint_id: str = None, username: str = None, limit: int = None):
    """Generate enhanced user report with all data."""
    
    console.print("\n[bold cyan]Enhanced Jira Quality Report[/bold cyan]\n")
    
    # Get issues
    console.print(f"[yellow]Project:[/yellow] {project_key or 'All'}")
    console.print(f"[yellow]Sprint:[/yellow] {sprint_id or 'All'}")
    console.print(f"[yellow]User:[/yellow] {username or 'All'}")
    console.print(f"[yellow]Limit:[/yellow] {limit or 'No limit'}\n")
    
    console.print("[cyan]Fetching issues...[/cyan]")
    issues = await get_user_issues(project_key, sprint_id, username)
    
    if not issues:
        console.print("[red]No issues found![/red]")
        return
    
    # Apply limit if specified
    if limit and limit > 0:
        issues = issues[:limit]
        console.print(f"[yellow]Limited to first {limit} issues[/yellow]")
    
    console.print(f"[green]Found {len(issues)} issues[/green]\n")
    
    # Check quality with enhanced data
    console.print("[cyan]Analyzing issues with worklogs and comments...[/cyan]")
    checker = IssueQualityChecker()
    
    batch_size = 10
    all_checks = []
    
    for i in range(0, len(issues), batch_size):
        batch = issues[i:i + batch_size]
        tasks = [checker.check_issue_quality(issue_key) for issue_key in batch]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for issue_key, result in zip(batch, results):
            if isinstance(result, Exception):
                console.print(f"  [red]Error {issue_key}: {result}[/red]")
            elif result:
                all_checks.append(result)
                score_color = "green" if result.quality_score == 100 else "yellow" if result.quality_score >= 70 else "red"
                console.print(f"  [{score_color}]{issue_key}: {result.quality_score:.0f}%[/{score_color}] | Time: {result.total_time_spent_formatted} | Logs: {len(result.worklogs)} | Comments: {len(result.comments)}")
        
        if i + batch_size < len(issues):
            await asyncio.sleep(0.5)
    
    if not all_checks:
        console.print("[red]No issues were processed![/red]")
        return
    
    console.print(f"\n[green]Analyzed {len(all_checks)} issues[/green]\n")
    
    # Generate enhanced user report
    user_reports = checker.generate_user_reports(all_checks)
    
    if not user_reports:
        console.print("[red]No report generated![/red]")
        return
    
    # Display enhanced reports
    sender = ReportSender()
    for report in user_reports:
        sender.display_user_report(report)
    
    # Ask for detailed view
    if all_checks and len(all_checks) <= 20:  # Only for reasonable number of issues
        try:
            show_details = Confirm.ask("\nWould you like to see detailed view of any specific issue?", default=False)
            if show_details:
                console.print(f"\n[yellow]Available issues:[/yellow]")
                for i, check in enumerate(all_checks, 1):
                    status_icon = "✓" if check.quality_score == 100 else "⚠" if check.quality_score >= 70 else "✗"
                    console.print(f"  {i:2d}. {status_icon} {check.issue_key} - {check.quality_score:.0f}% - {check.total_time_spent_formatted}")
                
                choice = Prompt.ask(f"\nEnter issue number (1-{len(all_checks)})", default="")
                if choice and choice.isdigit():
                    idx = int(choice) - 1
                    if 0 <= idx < len(all_checks):
                        sender.display_issue_details(all_checks[idx])
        except:
            pass
    
    # Save enhanced reports
    import json
    from datetime import datetime
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    json_file = f"reports/enhanced_quality_report_{timestamp}.json"
    csv_file = sender.export_to_csv(user_reports)
    
    # Save detailed JSON with all data
    enhanced_data = {
        "metadata": {
            "timestamp": timestamp,
            "project": project_key,
            "sprint": sprint_id,
            "user": username,
            "total_issues": len(all_checks),
            "issues_with_problems": len([c for c in all_checks if c.quality_score < 100])
        },
        "user_reports": [report.model_dump() for report in user_reports],
        "detailed_issues": [check.model_dump() for check in all_checks]
    }
    
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(enhanced_data, f, indent=2, ensure_ascii=False, default=str)
    
    console.print(f"\n[green]Enhanced reports saved:[/green]")
    console.print(f"  - CSV: {csv_file}")
    console.print(f"  - JSON (detailed): {json_file}")
    
    return all_checks


async def main():
    """Main execution."""
    
    parser = argparse.ArgumentParser(description="Enhanced Jira Quality Checker")
    parser.add_argument("--project", help="Project key (e.g., DS)")
    parser.add_argument("--sprint", help="Sprint ID")
    parser.add_argument("--user", help="Username")
    parser.add_argument("--limit", type=int, help="Limit number of issues to process")
    parser.add_argument("--issue", help="Check single issue (overrides other options)")
    
    args = parser.parse_args()
    
    console.print("\n" + "="*80)
    console.print("[bold blue]Enhanced Jira Quality Checker[/bold blue]")
    console.print("="*80)
    
    try:
        if args.issue:
            # Single issue mode
            console.print(f"\n[yellow]Single issue mode: {args.issue}[/yellow]\n")
            
            checker = IssueQualityChecker()
            result = await checker.check_issue_quality(args.issue)
            
            if result:
                sender = ReportSender()
                sender.display_issue_details(result)
                
                # Save single issue data
                import json
                json_file = f"issue_{args.issue.replace('-', '_')}_enhanced.json"
                with open(json_file, 'w', encoding='utf-8') as f:
                    json.dump(result.model_dump(), f, indent=2, ensure_ascii=False, default=str)
                console.print(f"[green]Data saved to: {json_file}[/green]")
            else:
                console.print("[red]Failed to analyze issue[/red]")
        
        else:
            # User report mode
            await enhanced_user_report(
                project_key=args.project,
                sprint_id=args.sprint,
                username=args.user,
                limit=args.limit
            )
    
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
