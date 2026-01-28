#!/usr/bin/env python3
"""Test user quality check - Non-interactive version"""

import asyncio
from rich.console import Console
from check_user_tasks import get_user_issues, get_projects
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

console = Console(force_terminal=True, legacy_windows=False)


async def main():
    console.print("\n[bold cyan]Testing User Quality Check[/bold cyan]\n")
    
    # Test with DS project and Payam Saemi
    project_key = "DS"
    username = "Payam Saemi"
    sprint_id = None  # All sprints
    
    console.print(f"[yellow]Project:[/yellow] {project_key}")
    console.print(f"[yellow]User:[/yellow] {username}")
    console.print(f"[yellow]Sprint:[/yellow] All sprints\n")
    
    # Get issues
    console.print("[cyan]Fetching issues...[/cyan]")
    issues = await get_user_issues(project_key, sprint_id, username)
    
    console.print(f"[green]Found {len(issues)} issues[/green]\n")
    
    if not issues:
        console.print("[red]No issues found![/red]")
        return
    
    # Check quality
    console.print("[cyan]Checking quality...[/cyan]")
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
                console.print(f"  [{score_color}]{issue_key}: {result.quality_score:.0f}%[/{score_color}]")
    
    console.print(f"\n[green]Checked {len(all_checks)} issues[/green]\n")
    
    # Generate report
    from models import UserIssueReport
    
    issues_with_problems = [check for check in all_checks if check.quality_score < 100]
    overall_quality_score = sum(check.quality_score for check in all_checks) / len(all_checks) if all_checks else 0
    
    user_report = UserIssueReport(
        username=username,
        email=None,
        total_issues=len(all_checks),
        issues_with_problems=len(issues_with_problems),
        quality_issues=issues_with_problems,
        overall_quality_score=overall_quality_score
    )
    
    sender = ReportSender()
    sender.display_user_report(user_report)
    
    # Save reports
    csv_file = sender.export_to_csv([user_report])
    
    # Export to JSON manually
    import json
    json_file = f"reports/test_report_{username.replace(' ', '_')}.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump([check.model_dump() for check in all_checks], f, indent=2, ensure_ascii=False, default=str)
    
    console.print(f"\n[green]Reports saved:[/green]")
    console.print(f"  - {csv_file}")
    console.print(f"  - {json_file}")


if __name__ == "__main__":
    asyncio.run(main())

