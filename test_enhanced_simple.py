#!/usr/bin/env python3
"""Test enhanced reporting - Simple version for PowerShell"""

import asyncio
import sys
from rich.console import Console
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

console = Console(force_terminal=True, legacy_windows=False)


async def main():
    """Main execution."""
    
    if len(sys.argv) < 2:
        console.print("[red]Usage: python test_enhanced_simple.py ISSUE_KEY[/red]")
        console.print("[yellow]Example: python test_enhanced_simple.py DS-980[/yellow]")
        sys.exit(1)
    
    issue_key = sys.argv[1]
    
    console.print("\n" + "="*80)
    console.print("[bold blue]Enhanced Issue Quality Check[/bold blue]")
    console.print("="*80 + "\n")
    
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
    console.print(f"[green]Priority:[/green] {result.priority}")
    console.print(f"[green]Quality Score:[/green] {result.quality_score}%")
    console.print(f"[green]Time Spent:[/green] {result.total_time_spent_formatted}")
    console.print(f"[green]Worklogs:[/green] {len(result.worklogs)} entries")
    console.print(f"[green]Comments:[/green] {len(result.comments)} entries")
    
    console.print(f"\n[yellow]Quality Checks:[/yellow]")
    console.print(f"  - Has Description: {'✓' if result.has_description else '✗'}")
    console.print(f"  - Has DoD: {'✓' if result.has_dod else '✗'}")
    console.print(f"  - Has Reviewer: {'✓' if result.has_reviewer else '✗'}")
    console.print(f"  - Has Acceptance Criteria: {'✓' if result.has_acceptance_criteria else '✗'}")
    
    if result.missing_fields:
        console.print(f"\n[red]Missing Fields:[/red]")
        for field in result.missing_fields:
            console.print(f"  - {field}")
    
    # Display detailed report
    sender = ReportSender()
    sender.display_issue_details(result)
    
    # Save to JSON
    import json
    json_file = f"issue_{issue_key.replace('-', '_')}_enhanced.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(result.model_dump(), f, indent=2, ensure_ascii=False, default=str)
    
    console.print(f"[green]Enhanced data saved to: {json_file}[/green]")


if __name__ == "__main__":
    asyncio.run(main())
