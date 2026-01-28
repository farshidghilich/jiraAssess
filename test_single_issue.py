#!/usr/bin/env python3
"""Test quality check for a single issue"""

import asyncio
from rich.console import Console
from issue_quality_checker import IssueQualityChecker

console = Console(force_terminal=True, legacy_windows=False)


async def main():
    issue_key = "DS-980"
    
    console.print(f"\n[bold cyan]Testing quality check for {issue_key}[/bold cyan]\n")
    
    checker = IssueQualityChecker()
    result = await checker.check_issue_quality(issue_key)
    
    if result:
        console.print(f"[green]Issue Key:[/green] {result.issue_key}")
        console.print(f"[green]Summary:[/green] {result.issue_summary}")
        console.print(f"[green]Assignee:[/green] {result.assignee}")
        console.print(f"[green]Status:[/green] {result.status}")
        console.print(f"\n[yellow]Quality Checks:[/yellow]")
        console.print(f"  - Has Description: {result.has_description}")
        console.print(f"  - Has DoD: {result.has_dod}")
        console.print(f"  - Has Reviewer: {result.has_reviewer}")
        console.print(f"  - Has Acceptance Criteria: {result.has_acceptance_criteria}")
        console.print(f"\n[cyan]Quality Score:[/cyan] {result.quality_score}%")
        
        if result.missing_fields:
            console.print(f"\n[red]Missing Fields:[/red]")
            for field in result.missing_fields:
                console.print(f"  - {field}")
        
        if result.issues_found:
            console.print(f"\n[red]Issues Found:[/red]")
            for issue in result.issues_found:
                console.print(f"  - {issue}")
    else:
        console.print("[red]Failed to check issue[/red]")


if __name__ == "__main__":
    asyncio.run(main())

