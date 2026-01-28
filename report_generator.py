import pandas as pd
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from models import ComparisonResult

console = Console()

class ReportGenerator:
    """Generates reports and exports data."""
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_summary_report(self, results: List[ComparisonResult], summary_stats: Dict[str, Any]) -> str:
        """Generate a comprehensive summary report."""
        
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("JIRA WORKLOG & TIMESHEET ANALYSIS REPORT")
        report_lines.append("=" * 80)
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        # Overall Statistics
        report_lines.append("OVERALL STATISTICS")
        report_lines.append("-" * 40)
        report_lines.append(f"Total Worklog Entries: {summary_stats.get('total_results', 0)}")
        report_lines.append(f"Discrepancies Found: {summary_stats.get('discrepancies', 0)}")
        report_lines.append(f"Discrepancy Rate: {summary_stats.get('discrepancy_rate', 0):.1%}")
        report_lines.append(f"No Timesheet Match: {summary_stats.get('no_timesheet_match', 0)}")
        report_lines.append(f"Average Comment Quality Score: {summary_stats.get('avg_quality_score', 0):.1f}/10")
        report_lines.append("")
        
        # Time Appropriateness Distribution
        report_lines.append("TIME APPROPRIATENESS DISTRIBUTION")
        report_lines.append("-" * 40)
        appropriateness_dist = summary_stats.get('appropriateness_distribution', {})
        for appropriateness, count in appropriateness_dist.items():
            percentage = (count / summary_stats.get('total_results', 1)) * 100
            report_lines.append(f"{appropriateness.capitalize()}: {count} ({percentage:.1f}%)")
        report_lines.append("")
        
        # User Statistics
        report_lines.append("USER STATISTICS")
        report_lines.append("-" * 40)
        user_stats = summary_stats.get('user_stats', {})
        for user, stats in user_stats.items():
            report_lines.append(f"User: {user}")
            report_lines.append(f"  Total Entries: {stats['total_entries']}")
            report_lines.append(f"  Discrepancies: {stats['discrepancies']}")
            report_lines.append(f"  Discrepancy Rate: {(stats['discrepancies'] / stats['total_entries']):.1%}")
            report_lines.append(f"  Total Jira Hours: {stats['total_jira_hours']:.1f}")
            report_lines.append(f"  Total Timesheet Hours: {stats['total_timesheet_hours']:.1f}")
            report_lines.append(f"  Average Quality Score: {stats['avg_quality_score']:.1f}/10")
            report_lines.append("")
        
        # Detailed Results
        report_lines.append("DETAILED RESULTS")
        report_lines.append("-" * 40)
        
        # Sort results by discrepancy flag and quality score
        sorted_results = sorted(results, key=lambda x: (not x.discrepancy_flag, -x.comment_quality_score))
        
        for result in sorted_results:
            report_lines.append(f"Issue: {result.issue_key}")
            report_lines.append(f"User: {result.user}")
            report_lines.append(f"Date: {result.date.strftime('%Y-%m-%d')}")
            report_lines.append(f"Jira Time: {result.jira_time_hours:.1f}h")
            report_lines.append(f"Timesheet Time: {result.timesheet_time_hours:.1f}h")
            report_lines.append(f"Difference: {result.time_difference:+.1f}h")
            report_lines.append(f"Quality Score: {result.comment_quality_score:.1f}/10")
            report_lines.append(f"Time Appropriateness: {result.time_appropriateness}")
            report_lines.append(f"Discrepancy Flag: {'YES' if result.discrepancy_flag else 'NO'}")
            report_lines.append(f"Analysis: {result.analysis_reasoning}")
            report_lines.append("-" * 40)
        
        return "\n".join(report_lines)
    
    def display_rich_summary(self, results: List[ComparisonResult], summary_stats: Dict[str, Any]):
        """Display a rich formatted summary in the console."""
        
        # Overall Statistics Panel
        stats_text = f"""
Total Worklog Entries: {summary_stats.get('total_results', 0)}
Discrepancies Found: {summary_stats.get('discrepancies', 0)}
Discrepancy Rate: {summary_stats.get('discrepancy_rate', 0):.1%}
Average Quality Score: {summary_stats.get('avg_quality_score', 0):.1f}/10
        """.strip()
        
        console.print(Panel(stats_text, title="Overall Statistics", border_style="green"))
        
        # Time Appropriateness Table
        appropriateness_table = Table(title="Time Appropriateness Distribution")
        appropriateness_table.add_column("Category", style="cyan")
        appropriateness_table.add_column("Count", justify="right", style="magenta")
        appropriateness_table.add_column("Percentage", justify="right", style="green")
        
        appropriateness_dist = summary_stats.get('appropriateness_distribution', {})
        total_results = summary_stats.get('total_results', 1)
        
        for appropriateness, count in appropriateness_dist.items():
            percentage = (count / total_results) * 100
            appropriateness_table.add_row(
                appropriateness.capitalize(),
                str(count),
                f"{percentage:.1f}%"
            )
        
        console.print(appropriateness_table)
        
        # User Statistics Table
        user_table = Table(title="User Statistics")
        user_table.add_column("User", style="cyan")
        user_table.add_column("Entries", justify="right", style="magenta")
        user_table.add_column("Discrepancies", justify="right", style="red")
        user_table.add_column("Discrepancy Rate", justify="right", style="yellow")
        user_table.add_column("Avg Quality", justify="right", style="green")
        
        user_stats = summary_stats.get('user_stats', {})
        for user, stats in user_stats.items():
            discrepancy_rate = (stats['discrepancies'] / stats['total_entries']) * 100
            user_table.add_row(
                user,
                str(stats['total_entries']),
                str(stats['discrepancies']),
                f"{discrepancy_rate:.1f}%",
                f"{stats['avg_quality_score']:.1f}"
            )
        
        console.print(user_table)
    
    def export_to_csv(self, results: List[ComparisonResult], filename: Optional[str] = None) -> str:
        """Export results to CSV file."""
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jira_analysis_report_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        # Convert results to DataFrame
        data = []
        for result in results:
            data.append({
                'user': result.user,
                'issue_key': result.issue_key,
                'date': result.date.strftime('%Y-%m-%d'),
                'jira_time_hours': result.jira_time_hours,
                'timesheet_time_hours': result.timesheet_time_hours,
                'time_difference': result.time_difference,
                'comment_quality_score': result.comment_quality_score,
                'time_appropriateness': result.time_appropriateness,
                'discrepancy_flag': result.discrepancy_flag,
                'analysis_reasoning': result.analysis_reasoning
            })
        
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False)
        
        console.print(f"[green]Report exported to: {filepath}[/green]")
        return str(filepath)
    
    def export_summary_to_csv(self, summary_stats: Dict[str, Any], filename: Optional[str] = None) -> str:
        """Export summary statistics to CSV."""
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jira_analysis_summary_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        # Create summary data
        summary_data = {
            'metric': [
                'total_results',
                'discrepancies',
                'discrepancy_rate',
                'no_timesheet_match',
                'avg_quality_score'
            ],
            'value': [
                summary_stats.get('total_results', 0),
                summary_stats.get('discrepancies', 0),
                summary_stats.get('discrepancy_rate', 0),
                summary_stats.get('no_timesheet_match', 0),
                summary_stats.get('avg_quality_score', 0)
            ]
        }
        
        df = pd.DataFrame(summary_data)
        df.to_csv(filepath, index=False)
        
        console.print(f"[green]Summary exported to: {filepath}[/green]")
        return str(filepath)
    
    def save_text_report(self, report_text: str, filename: Optional[str] = None) -> str:
        """Save text report to file."""
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jira_analysis_report_{timestamp}.txt"
        
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        console.print(f"[green]Text report saved to: {filepath}[/green]")
        return str(filepath)
