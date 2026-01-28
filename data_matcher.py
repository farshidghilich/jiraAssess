from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
from rich.console import Console

from models import WorklogEntry, TimesheetEntry, AnalysisResult, ComparisonResult

console = Console()

class DataMatcher:
    """Matches Jira worklogs with timesheet entries."""
    
    def __init__(self, time_tolerance_hours: float = 0.5):
        self.time_tolerance_hours = time_tolerance_hours
    
    def normalize_user_name(self, name: str) -> str:
        """Normalize user names for matching."""
        return name.lower().strip().replace(" ", "")
    
    def convert_time_spent_to_hours(self, time_spent: str) -> float:
        """Convert Jira time spent string to hours."""
        if not time_spent:
            return 0.0
        
        # Remove whitespace and convert to lowercase
        time_spent = time_spent.strip().lower()
        
        total_hours = 0.0
        
        # Parse different time formats
        if 'w' in time_spent:  # weeks
            weeks = float(time_spent.split('w')[0])
            total_hours += weeks * 40  # Assuming 40 hours per week
        
        if 'd' in time_spent:  # days
            days = float(time_spent.split('d')[0].split()[-1])
            total_hours += days * 8  # Assuming 8 hours per day
        
        if 'h' in time_spent:  # hours
            hours = float(time_spent.split('h')[0].split()[-1])
            total_hours += hours
        
        if 'm' in time_spent:  # minutes
            minutes = float(time_spent.split('m')[0].split()[-1])
            total_hours += minutes / 60
        
        return total_hours
    
    def find_matching_timesheet_entries(
        self, 
        worklog: WorklogEntry, 
        timesheet_entries: List[TimesheetEntry]
    ) -> List[TimesheetEntry]:
        """Find timesheet entries that match a worklog."""
        
        matches = []
        worklog_date = worklog.started.date()
        worklog_user = self.normalize_user_name(worklog.author)
        
        for entry in timesheet_entries:
            entry_date = entry.date.date()
            entry_user = self.normalize_user_name(entry.user)
            
            # Check if user and date match
            if entry_user == worklog_user and entry_date == worklog_date:
                matches.append(entry)
        
        return matches
    
    def match_worklogs_with_timesheets(
        self, 
        worklogs_with_analysis: List[Tuple[WorklogEntry, AnalysisResult]],
        timesheet_entries: List[TimesheetEntry]
    ) -> List[ComparisonResult]:
        """Match worklogs with timesheet entries and create comparison results."""
        
        results = []
        
        # Group timesheet entries by user and date for efficient lookup
        timesheet_lookup = defaultdict(list)
        for entry in timesheet_entries:
            key = (self.normalize_user_name(entry.user), entry.date.date())
            timesheet_lookup[key].append(entry)
        
        for worklog, analysis in worklogs_with_analysis:
            worklog_hours = self.convert_time_spent_to_hours(worklog.time_spent)
            
            # Find matching timesheet entries
            lookup_key = (
                self.normalize_user_name(worklog.author), 
                worklog.started.date()
            )
            matching_entries = timesheet_lookup.get(lookup_key, [])
            
            if matching_entries:
                # Sum up all timesheet hours for this user/date
                total_timesheet_hours = sum(entry.hours for entry in matching_entries)
                
                # Calculate difference
                time_difference = worklog_hours - total_timesheet_hours
                
                # Determine if there's a significant discrepancy
                discrepancy_flag = abs(time_difference) > self.time_tolerance_hours
                
                result = ComparisonResult(
                    user=worklog.author,
                    issue_key=worklog.issue_key,
                    jira_time_hours=worklog_hours,
                    timesheet_time_hours=total_timesheet_hours,
                    time_difference=time_difference,
                    comment_quality_score=analysis.quality_score,
                    time_appropriateness=analysis.time_appropriateness,
                    discrepancy_flag=discrepancy_flag,
                    analysis_reasoning=analysis.reasoning,
                    date=worklog.started
                )
                
                results.append(result)
            else:
                # No matching timesheet entry found
                result = ComparisonResult(
                    user=worklog.author,
                    issue_key=worklog.issue_key,
                    jira_time_hours=worklog_hours,
                    timesheet_time_hours=0.0,
                    time_difference=worklog_hours,
                    comment_quality_score=analysis.quality_score,
                    time_appropriateness=analysis.time_appropriateness,
                    discrepancy_flag=True,  # Flag as discrepancy since no timesheet entry
                    analysis_reasoning=f"{analysis.reasoning} | No matching timesheet entry found",
                    date=worklog.started
                )
                
                results.append(result)
        
        console.print(f"[green]Matched {len(results)} worklogs with timesheet data[/green]")
        return results
    
    def get_matching_summary(self, results: List[ComparisonResult]) -> Dict[str, any]:
        """Get summary statistics for matching results."""
        
        if not results:
            return {}
        
        total_results = len(results)
        discrepancies = sum(1 for r in results if r.discrepancy_flag)
        no_timesheet_match = sum(1 for r in results if r.timesheet_time_hours == 0.0)
        
        # Quality score statistics
        quality_scores = [r.comment_quality_score for r in results]
        avg_quality_score = sum(quality_scores) / len(quality_scores)
        
        # Time appropriateness distribution
        appropriateness_counts = defaultdict(int)
        for result in results:
            appropriateness_counts[result.time_appropriateness] += 1
        
        # User statistics
        user_stats = defaultdict(lambda: {
            'total_entries': 0,
            'discrepancies': 0,
            'total_jira_hours': 0.0,
            'total_timesheet_hours': 0.0,
            'avg_quality_score': 0.0
        })
        
        for result in results:
            user_stats[result.user]['total_entries'] += 1
            if result.discrepancy_flag:
                user_stats[result.user]['discrepancies'] += 1
            user_stats[result.user]['total_jira_hours'] += result.jira_time_hours
            user_stats[result.user]['total_timesheet_hours'] += result.timesheet_time_hours
        
        # Calculate average quality scores per user
        for user in user_stats:
            user_results = [r for r in results if r.user == user]
            if user_results:
                user_stats[user]['avg_quality_score'] = sum(r.comment_quality_score for r in user_results) / len(user_results)
        
        return {
            'total_results': total_results,
            'discrepancies': discrepancies,
            'discrepancy_rate': discrepancies / total_results if total_results > 0 else 0,
            'no_timesheet_match': no_timesheet_match,
            'avg_quality_score': avg_quality_score,
            'appropriateness_distribution': dict(appropriateness_counts),
            'user_stats': dict(user_stats)
        }
