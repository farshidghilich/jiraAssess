import httpx
import asyncio
from datetime import datetime
from typing import List, Optional, Dict, Any
from rich.console import Console
from rich.progress import Progress, TaskID
import re
import requests
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from config import Config
from models import WorklogEntry, CommentEntry

console = Console()

def parse_jira_datetime(date_str: str) -> datetime:
    """Parse Jira datetime string which can be in different formats."""
    try:
        # Try standard ISO format first
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    except ValueError:
        try:
            # Handle format like '2025-06-08T06:33:42.827+0000'
            # Convert +0000 to +00:00
            if '+0000' in date_str:
                date_str = date_str.replace('+0000', '+00:00')
            elif '-0000' in date_str:
                date_str = date_str.replace('-0000', '-00:00')
            return datetime.fromisoformat(date_str)
        except ValueError:
            # Fallback to basic parsing
            return datetime.strptime(date_str.split('.')[0], '%Y-%m-%dT%H:%M:%S')

class JiraClient:
    """Client for interacting with Jira REST API."""
    
    def __init__(self, require_openai=True):
        self.config = Config()
        self.config.validate(require_openai=require_openai)
        
        self.base_url = f"{self.config.JIRA_URL}/rest/api/2"
        
        # Determine authentication method
        auth_method = self.config.get_auth_method()
        
        if auth_method == 'pat':
            # Personal Access Token authentication
            self.auth = None
            self.headers = {
                'Authorization': f'Bearer {self.config.JIRA_PERSONAL_ACCESS_TOKEN}',
                'Content-Type': 'application/json'
            }
            console.print("[green]Using Personal Access Token authentication[/green]")
        elif auth_method == 'basic':
            # Basic authentication (username/password)
            self.auth = (self.config.JIRA_USERNAME, self.config.JIRA_PASSWORD)
            self.headers = {'Content-Type': 'application/json'}
            console.print("[green]Using Basic authentication (username/password)[/green]")
        else:
            raise ValueError("No valid authentication method configured")
        
    async def _make_request(self, url: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Make an authenticated request to Jira API."""
        # Use requests library in a thread executor since httpx has SSL issues with this server
        def sync_request():
            response = requests.get(
                url,
                auth=self.auth,
                headers=self.headers,
                params=params or {},
                timeout=self.config.REQUEST_TIMEOUT,
                verify=False
            )
            response.raise_for_status()
            return response.json()
        
        # Run the sync request in a thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, sync_request)
    
    async def get_all_projects(self) -> List[Dict[str, Any]]:
        """Fetch all projects from Jira."""
        url = f"{self.base_url}/project"
        params = {"expand": "description"}
        
        try:
            projects = await self._make_request(url, params)
            
            # Filter by project keys if specified
            project_filter = self.config.get_project_filter()
            if project_filter:
                filtered_projects = [p for p in projects if p['key'] in project_filter]
                console.print(f"[green]Found {len(projects)} total projects, filtered to {len(filtered_projects)} specified projects[/green]")
                console.print(f"[cyan]Filtered projects: {', '.join([p['key'] for p in filtered_projects])}[/cyan]")
                return filtered_projects
            else:
                console.print(f"[green]Found {len(projects)} projects[/green]")
                return projects
        except Exception as e:
            console.print(f"[red]Error fetching projects: {e}[/red]")
            return []
    
    async def get_issues_for_project(self, project_key: str, start_at: int = 0) -> List[Dict[str, Any]]:
        """Fetch all issues for a specific project."""
        url = f"{self.base_url}/search"
        
        # Build JQL query with date filters
        jql_parts = [f"project = {project_key}"]
        
        start_date, end_date = self.config.get_date_filter()
        if start_date:
            jql_parts.append(f"updated >= '{start_date.strftime('%Y-%m-%d')}'")
        if end_date:
            jql_parts.append(f"updated <= '{end_date.strftime('%Y-%m-%d')}'")
        
        jql_query = " AND ".join(jql_parts)
        
        params = {
            "jql": jql_query,
            "startAt": start_at,
            "maxResults": self.config.MAX_RESULTS_PER_PAGE,
            "fields": "key,summary,worklog,comment"
        }
        
        try:
            response = await self._make_request(url, params)
            return response.get("issues", [])
        except Exception as e:
            console.print(f"[red]Error fetching issues for project {project_key}: {e}[/red]")
            return []
    
    async def get_all_issues(self) -> List[Dict[str, Any]]:
        """Fetch all issues from all projects."""
        projects = await self.get_all_projects()
        all_issues = []
        
        with Progress() as progress:
            task = progress.add_task("[green]Fetching issues...", total=len(projects))
            
            for project in projects:
                project_key = project["key"]
                console.print(f"Fetching issues for project: {project_key}")
                
                start_at = 0
                while True:
                    issues = await self.get_issues_for_project(project_key, start_at)
                    if not issues:
                        break
                    
                    all_issues.extend(issues)
                    start_at += len(issues)
                    
                    if len(issues) < self.config.MAX_RESULTS_PER_PAGE:
                        break
                
                progress.update(task, advance=1)
        
        console.print(f"[green]Total issues fetched: {len(all_issues)}[/green]")
        return all_issues
    
    async def get_worklogs_for_issue(self, issue_key: str) -> List[WorklogEntry]:
        """Fetch all worklogs for a specific issue."""
        url = f"{self.base_url}/issue/{issue_key}/worklog"
        
        try:
            response = await self._make_request(url)
            worklogs = response.get("worklogs", [])
            
            worklog_entries = []
            start_date, end_date = self.config.get_date_filter()
            
            for worklog in worklogs:
                # Filter by date range if specified
                worklog_date = parse_jira_datetime(worklog["started"])
                if start_date and worklog_date.date() < start_date.date():
                    continue
                if end_date and worklog_date.date() > end_date.date():
                    continue
                
                # Handle different comment formats (API v2 vs v3)
                comment_text = None
                if worklog.get("comment"):
                    if isinstance(worklog["comment"], str):
                        comment_text = worklog["comment"]
                    elif isinstance(worklog["comment"], dict):
                        # API v3 format
                        comment_text = worklog["comment"].get("content", [{}])[0].get("text", "")
                
                entry = WorklogEntry(
                    worklog_id=worklog["id"],
                    issue_key=issue_key,
                    author=worklog["author"]["displayName"],
                    time_spent_seconds=worklog["timeSpentSeconds"],
                    time_spent=worklog["timeSpent"],
                    comment=comment_text,
                    created=parse_jira_datetime(worklog["created"]),
                    updated=parse_jira_datetime(worklog["updated"]),
                    started=parse_jira_datetime(worklog["started"])
                )
                worklog_entries.append(entry)
            
            return worklog_entries
        except Exception as e:
            console.print(f"[red]Error fetching worklogs for issue {issue_key}: {e}[/red]")
            return []
    
    async def get_comments_for_issue(self, issue_key: str) -> List[CommentEntry]:
        """Fetch all comments for a specific issue."""
        url = f"{self.base_url}/issue/{issue_key}/comment"
        
        try:
            response = await self._make_request(url)
            comments = response.get("comments", [])
            
            comment_entries = []
            start_date, end_date = self.config.get_date_filter()
            
            for comment in comments:
                # Filter by date range if specified
                comment_date = parse_jira_datetime(comment["created"])
                if start_date and comment_date.date() < start_date.date():
                    continue
                if end_date and comment_date.date() > end_date.date():
                    continue
                
                # Handle different comment formats (API v2 vs v3)
                body_content = ""
                if comment.get("body"):
                    if isinstance(comment["body"], str):
                        # API v2 format - direct string
                        body_content = comment["body"]
                    elif isinstance(comment["body"], dict):
                        # API v3 format - Atlassian Document Format
                        if comment["body"].get("content"):
                            for content_block in comment["body"]["content"]:
                                if content_block.get("type") == "paragraph":
                                    for text_block in content_block.get("content", []):
                                        if text_block.get("type") == "text":
                                            body_content += text_block.get("text", "")
                
                entry = CommentEntry(
                    comment_id=comment["id"],
                    issue_key=issue_key,
                    author=comment["author"]["displayName"],
                    body=body_content,
                    created=parse_jira_datetime(comment["created"]),
                    updated=parse_jira_datetime(comment["updated"])
                )
                comment_entries.append(entry)
            
            return comment_entries
        except Exception as e:
            console.print(f"[red]Error fetching comments for issue {issue_key}: {e}[/red]")
            return []
    
    async def get_all_worklogs_and_comments(self) -> tuple[List[WorklogEntry], List[CommentEntry]]:
        """Fetch all worklogs and comments from all issues."""
        issues = await self.get_all_issues()
        all_worklogs = []
        all_comments = []
        
        with Progress() as progress:
            task = progress.add_task("[green]Processing issues...", total=len(issues))
            
            for issue in issues:
                issue_key = issue["key"]
                
                # Fetch worklogs and comments concurrently
                worklogs_task = self.get_worklogs_for_issue(issue_key)
                comments_task = self.get_comments_for_issue(issue_key)
                
                worklogs, comments = await asyncio.gather(worklogs_task, comments_task)
                
                all_worklogs.extend(worklogs)
                all_comments.extend(comments)
                
                progress.update(task, advance=1)
        
        console.print(f"[green]Total worklogs: {len(all_worklogs)}[/green]")
        console.print(f"[green]Total comments: {len(all_comments)}[/green]")
        
        return all_worklogs, all_comments
