#!/usr/bin/env python3
"""
Jira Assessment Tool - Main Application

A comprehensive tool for analyzing Jira Data Center worklogs and timesheet data.
"""

import asyncio
import click
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from config import Config
from jira_client import JiraClient
from openai_analyzer import OpenAIAnalyzer
from timesheet_processor import TimesheetProcessor
from data_matcher import DataMatcher
from report_generator import ReportGenerator

console = Console()

@click.command()
@click.option('--timesheet', '-t', required=True, help='Path to Excel timesheet file')
@click.option('--sheet-name', '-s', help='Specific sheet name in Excel file (optional)')
@click.option('--output-dir', '-o', default='reports', help='Output directory for reports')
@click.option('--time-tolerance', default=0.5, help='Time tolerance in hours for discrepancy detection')
@click.option('--export-csv', is_flag=True, help='Export results to CSV')
@click.option('--export-text', is_flag=True, help='Export detailed text report')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
def main(timesheet, sheet_name, output_dir, time_tolerance, export_csv, export_text, verbose):
    """Jira Data Center Assessment Tool - Analyze worklogs and timesheet data."""
    
    console.print(Panel.fit(
        "[bold blue]Jira Data Center Assessment Tool[/bold blue]\n"
        "Analyzing worklogs and timesheet data for quality and accuracy",
        border_style="blue"
    ))
    
    try:
        # Run the main analysis
        asyncio.run(run_analysis(
            timesheet=timesheet,
            sheet_name=sheet_name,
            output_dir=output_dir,
            time_tolerance=time_tolerance,
            export_csv=export_csv,
            export_text=export_text,
            verbose=verbose
        ))
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Analysis interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        if verbose:
            import traceback
            console.print(f"[red]{traceback.format_exc()}[/red]")

async def run_analysis(timesheet, sheet_name, output_dir, time_tolerance, export_csv, export_text, verbose):
    """Run the complete analysis workflow."""
    
    # Initialize components
    console.print("[green]Initializing components...[/green]")
    
    jira_client = JiraClient()
    openai_analyzer = OpenAIAnalyzer()
    timesheet_processor = TimesheetProcessor(timesheet)
    data_matcher = DataMatcher(time_tolerance_hours=time_tolerance)
    report_generator = ReportGenerator(output_dir)
    
    # Step 1: Load timesheet data
    console.print("\n[blue]Step 1: Loading timesheet data...[/blue]")
    timesheet_entries = timesheet_processor.load_and_parse(sheet_name)
    
    # Show filtering configuration
    from config import Config
    config = Config()
    project_filter = config.get_project_filter()
    start_date, end_date = config.get_date_filter()
    
    if project_filter:
        console.print(f"[cyan]Project filter: {', '.join(project_filter)}[/cyan]")
    if start_date or end_date:
        date_range = f"{start_date.strftime('%Y-%m-%d') if start_date else 'all'} to {end_date.strftime('%Y-%m-%d') if end_date else 'all'}"
        console.print(f"[cyan]Date filter: {date_range}[/cyan]")
    
    if not timesheet_entries:
        console.print("[red]No timesheet entries found![/red]")
        return
    
    # Display timesheet summary
    timesheet_stats = timesheet_processor.get_summary_stats(timesheet_entries)
    console.print(f"[green]Loaded {timesheet_stats['total_entries']} timesheet entries")
    console.print(f"[green]Total hours: {timesheet_stats['total_hours']:.1f}")
    console.print(f"[green]Unique users: {timesheet_stats['unique_users']}[/green]")
    
    # Step 2: Fetch Jira Data Center data
    console.print("\n[blue]Step 2: Fetching Jira Data Center worklogs and comments...[/blue]")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Fetching data from Jira Data Center...", total=None)
        
        worklogs, comments = await jira_client.get_all_worklogs_and_comments()
        
        progress.update(task, description="Data fetched successfully!")
    
    if not worklogs:
        console.print("[red]No worklogs found in Jira![/red]")
        return
    
    console.print(f"[green]Found {len(worklogs)} worklogs and {len(comments)} comments[/green]")
    
    # Step 3: Analyze worklogs with OpenAI
    console.print("\n[blue]Step 3: Analyzing worklog comments...[/blue]")
    
    worklogs_with_analysis = await openai_analyzer.analyze_worklogs(worklogs)
    
    # Step 4: Match worklogs with timesheet data
    console.print("\n[blue]Step 4: Matching worklogs with timesheet data...[/blue]")
    
    comparison_results = data_matcher.match_worklogs_with_timesheets(
        worklogs_with_analysis, 
        timesheet_entries
    )
    
    # Step 5: Generate summary statistics
    console.print("\n[blue]Step 5: Generating summary statistics...[/blue]")
    
    summary_stats = data_matcher.get_matching_summary(comparison_results)
    
    # Step 6: Display results
    console.print("\n[blue]Step 6: Displaying results...[/blue]")
    
    report_generator.display_rich_summary(comparison_results, summary_stats)
    
    # Step 7: Export reports if requested
    if export_csv or export_text:
        console.print("\n[blue]Step 7: Exporting reports...[/blue]")
        
        if export_csv:
            csv_file = report_generator.export_to_csv(comparison_results)
            summary_csv_file = report_generator.export_summary_to_csv(summary_stats)
        
        if export_text:
            report_text = report_generator.generate_summary_report(comparison_results, summary_stats)
            text_file = report_generator.save_text_report(report_text)
    
    # Final summary
    console.print("\n" + "="*60)
    console.print("[bold green]Analysis Complete![/bold green]")
    console.print(f"[green]Processed {len(comparison_results)} worklog entries[/green]")
    console.print(f"[green]Found {summary_stats.get('discrepancies', 0)} discrepancies[/green]")
    console.print(f"[green]Average comment quality: {summary_stats.get('avg_quality_score', 0):.1f}/10[/green]")
    
    if export_csv or export_text:
        console.print(f"[green]Reports saved to: {output_dir}[/green]")

if __name__ == "__main__":
    main()
