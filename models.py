from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class WorklogEntry(BaseModel):
    """Represents a worklog entry from Jira."""
    worklog_id: str
    issue_key: str
    author: str
    time_spent_seconds: int
    time_spent: str
    comment: Optional[str] = None
    created: datetime
    updated: datetime
    started: datetime


class CommentEntry(BaseModel):
    """Represents a comment from Jira."""
    comment_id: str
    issue_key: str
    author: str
    body: str
    created: datetime
    updated: datetime


class TimesheetEntry(BaseModel):
    """Represents a timesheet entry from Excel."""
    user: str
    date: datetime
    hours: float
    project: Optional[str] = None
    description: Optional[str] = None


class AnalysisResult(BaseModel):
    """Result of OpenAI analysis for a comment."""
    quality_score: float  # 0-10 scale
    is_descriptive: bool
    is_vague: bool
    time_appropriateness: str  # "appropriate", "inflated", "deflated"
    reasoning: str


class ComparisonResult(BaseModel):
    """Result of comparing Jira worklog with timesheet entry."""
    user: str
    issue_key: str
    jira_time_hours: float
    timesheet_time_hours: float
    time_difference: float
    comment_quality_score: float
    time_appropriateness: str
    discrepancy_flag: bool
    analysis_reasoning: str
    date: datetime


class WorklogEntry(BaseModel):
    """Worklog entry for an issue."""
    author: str
    time_spent: str  # e.g., "2h 30m"
    time_spent_seconds: int
    started: datetime
    comment: Optional[str] = None


class CommentEntry(BaseModel):
    """Comment entry for an issue."""
    author: str
    body: str
    created: datetime
    updated: Optional[datetime] = None


class IssueQualityCheck(BaseModel):
    """Result of quality check for a Jira issue."""
    issue_key: str
    issue_summary: str
    assignee: Optional[str] = None
    reporter: Optional[str] = None
    status: str
    priority: Optional[str] = None
    has_description: bool
    has_dod: bool  # Definition of Done
    has_reviewer: bool
    has_acceptance_criteria: bool
    missing_fields: List[str]
    quality_score: float  # 0-100 scale
    issues_found: List[str]
    created: datetime
    updated: datetime
    # New fields
    worklogs: List[WorklogEntry] = []
    comments: List[CommentEntry] = []
    total_time_spent: int = 0  # Total seconds
    total_time_spent_formatted: str = ""  # e.g., "8h 30m"
    reviewers: List[str] = []  # list of reviewer display names (if found)


class UserIssueReport(BaseModel):
    """Report of issue quality problems for a specific user."""
    username: str
    email: Optional[str] = None
    total_issues: int
    issues_with_problems: int
    quality_issues: List[IssueQualityCheck]  # Issues with problems
    # All issues (with and without problems)
    all_issues: List[IssueQualityCheck] = []
    overall_quality_score: float
    total_time_spent: int = 0  # Total seconds across all issues
    total_time_spent_formatted: str = ""  # e.g., "40h 15m"
