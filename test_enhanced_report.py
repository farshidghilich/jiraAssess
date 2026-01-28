#!/usr/bin/env python3
"""Test enhanced reporting with worklogs and comments"""

import asyncio
from rich.console import Console
from rich.prompt import Prompt
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

console = Console(force_terminal=True, legacy_windows=False)


async def test_single_issue_with_details():
    """Test single issue with full details including worklogs and comments."""
    
    console.print("\n[bold cyan]Enhanced Issue Quality Check Test[/bold cyan]\n")
    
    # Test with a known issue
    issue_key = "DS-980"  # You can change this
    
    console.print(f"[yellow]Testing issue: {issue_key}[/yellow]\n")
    
    checker = IssueQualityChecker()
    result = await checker.check_issue_quality(issue_key)
    
    if not result:
        console.print("[red]Failed to check issue[/red]")
        return
    
    # Display basic info
    console.print(f"[green]Issue Key:[/green] {result.issue_key}")
    console.print(f"[green]Summary:[/green] {result.issue_summary}")
    console.print(f"[green]Assignee:[/green] {result.assignee}")
    console.print(f"[green]Status:[/green] {result.status}")
    console.print(f"[green]Quality Score:[/green] {result.quality_score}%")
    console.print(f"[green]Time Spent:[/green] {result.total_time_spent_formatted}")
    console.print(f"[green]Worklogs:[/green] {len(result.worklogs)} entries")
    console.print(f"[green]Comments:[/green] {len(result.comments)} entries")
    
    # Display detailed report
    sender = ReportSender()
    sender.display_issue_details(result)
    
    return result


async def test_user_report_with_all_issues():
    """Test user report showing all issues (with and without problems)."""
    
    console.print("\n[bold cyan]Enhanced User Report Test[/bold cyan]\n")
    
    # Test with DS project and Payam Saemi (limited to 5 issues for demo)
    from check_user_tasks import get_user_issues
    
    project_key = "DS"
    username = "Payam Saemi"
    
    console.print(f"[yellow]Project:[/yellow] {project_key}")
    console.print(f"[yellow]User:[/yellow] {username}")
    console.print(f"[yellow]Limit:[/yellow] First 5 issues for demo\n")
    
    # Get issues (limit to 5 for demo)
    console.print("[cyan]Fetching issues...[/cyan]")
    issues = await get_user_issues(project_key, None, username)
    
    if not issues:
        console.print("[red]No issues found![/red]")
        return
    
    # Limit to first 5 issues for demo
    issues = issues[:5]
    console.print(f"[green]Found {len(issues)} issues (limited for demo)[/green]\n")
    
    # Check quality with enhanced data
    console.print("[cyan]Checking quality with worklogs and comments...[/cyan]")
    checker = IssueQualityChecker()
    
    all_checks = []
    for issue_key in issues:
        console.print(f"  Processing {issue_key}...")
        result = await checker.check_issue_quality(issue_key)
        if result:
            all_checks.append(result)
            console.print(f"    ✓ Score: {result.quality_score:.0f}%, Time: {result.total_time_spent_formatted}, Worklogs: {len(result.worklogs)}, Comments: {len(result.comments)}")
    
    if not all_checks:
        console.print("[red]No issues were processed![/red]")
        return
    
    # Generate enhanced user report
    console.print(f"\n[cyan]Generating enhanced report...[/cyan]")
    user_reports = checker.generate_user_reports(all_checks)
    
    if not user_reports:
        console.print("[red]No report generated![/red]")
        return
    
    # Display enhanced report
    sender = ReportSender()
    for report in user_reports:
        sender.display_user_report(report)
    
    # Ask if user wants to see details of a specific issue
    if all_checks:
        console.print(f"\n[yellow]Available issues for detailed view:[/yellow]")
        for i, check in enumerate(all_checks, 1):
            console.print(f"  {i}. {check.issue_key} - {check.quality_score:.0f}% - {check.total_time_spent_formatted}")
        
        try:
            choice = Prompt.ask(f"\nEnter issue number (1-{len(all_checks)}) for details, or press Enter to skip", default="")
            if choice and choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(all_checks):
                    sender.display_issue_details(all_checks[idx])
        except:
            pass
    
    # Save enhanced reports
    timestamp = asyncio.get_event_loop().time()
    json_file = f"reports/enhanced_report_{username.replace(' ', '_')}.json"
    
    import json
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump([check.model_dump() for check in all_checks], f, indent=2, ensure_ascii=False, default=str)
    
    console.print(f"\n[green]Enhanced report saved: {json_file}[/green]")


async def main():
    """Main execution."""
    
    console.print("\n" + "="*80)
    console.print("[bold blue]Enhanced Jira Quality Checker Test[/bold blue]")
    console.print("="*80)
    
    console.print("\n[yellow]What would you like to test?[/yellow]")
    console.print("1. Single issue with full details (worklogs + comments)")
    console.print("2. User report with all issues (enhanced)")
    console.print("3. Both")
    
    try:
        choice = Prompt.ask("Enter your choice (1-3)", choices=["1", "2", "3"], default="3")
        
        if choice in ["1", "3"]:
            await test_single_issue_with_details()
        
        if choice in ["2", "3"]:
            await test_user_report_with_all_issues()
            
    except KeyboardInterrupt:
        console.print("\n[yellow]Test cancelled by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error during test: {e}[/red]")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
