#!/usr/bin/env python3
"""
Check tasks quality for a specific user in project/sprint
"""

import asyncio
import sys
from config import Config
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender
from jira_client import JiraClient
from rich.console import Console
from rich.prompt import Prompt, IntPrompt
from rich.table import Table

console = Console(force_terminal=True, legacy_windows=False)


async def get_projects():
    """Get list of projects"""
    try:
        client = JiraClient(require_openai=False)
        projects = await client.get_all_projects()
        return projects
    except Exception as e:
        console.print(f"[red]Error fetching projects: {e}[/red]")
        return []


async def get_sprints(project_key):
    """Get list of sprints for a project"""
    config = Config()
    import requests
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    base_url = f"{config.JIRA_URL}/rest/agile/1.0"
    auth = (config.JIRA_USERNAME, config.JIRA_PASSWORD)
    headers = {
        'Content-Type': 'application/json'
    }
    
    def sync_get_sprints():
        try:
            # First find the board
            response = requests.get(
                f"{base_url}/board",
                auth=auth,
                headers=headers,
                params={"projectKeyOrId": project_key},
                timeout=30,
                verify=False
            )
            
            if response.status_code != 200:
                return []
            
            boards = response.json().get('values', [])
            if not boards:
                return []
            
            board_id = boards[0]['id']
            
            # Now get the sprints (including active and future ones)
            response = requests.get(
                f"{base_url}/board/{board_id}/sprint",
                auth=auth,
                headers=headers,
                params={
                    "maxResults": 100,
                    "state": "active,future,closed"  # Get all sprint states
                },
                timeout=30,
                verify=False
            )
            
            if response.status_code == 200:
                sprints = response.json().get('values', [])
                # Sort: active first, then future, then closed (by id descending)
                active = [s for s in sprints if s.get('state') == 'active']
                future = [s for s in sprints if s.get('state') == 'future']
                closed = [s for s in sprints if s.get('state') == 'closed']
                closed.sort(key=lambda x: x.get('id', 0), reverse=True)
                
                return active + future + closed
            return []
            
        except Exception as e:
            console.print(f"[yellow]Error fetching sprints: {e}[/yellow]")
            return []
    
    # Run the sync function in a thread executor
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, sync_get_sprints)


async def get_users_in_project(project_key):
    """Get list of users in a project"""
    config = Config()
    import requests
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    base_url = f"{config.JIRA_URL}/rest/api/2"
    auth = (config.JIRA_USERNAME, config.JIRA_PASSWORD)
    headers = {
        'Content-Type': 'application/json'
    }
    
    def sync_get_users():
        try:
            # Get project issues
            response = requests.get(
                f"{base_url}/search",
                auth=auth,
                headers=headers,
                params={
                    "jql": f"project = {project_key}",
                    "maxResults": 1000,
                    "fields": "assignee"
                },
                timeout=30,
                verify=False
            )
            
            if response.status_code != 200:
                return {}
            
            issues = response.json().get('issues', [])
            
            # Extract unique users
            users = {}
            for issue in issues:
                assignee = issue.get('fields', {}).get('assignee')
                if assignee:
                    username = assignee.get('displayName', 'Unknown')
                    email = assignee.get('emailAddress', '')
                    if username not in users:
                        users[username] = email
            
            return users
            
        except Exception as e:
            console.print(f"[yellow]Error fetching users: {e}[/yellow]")
            return {}
    
    # Run the sync function in a thread executor
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, sync_get_users)


async def get_user_issues(project_key=None, sprint_id=None, username=None):
    """Get issues for a user with specific filters"""
    config = Config()
    import requests
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    base_url = f"{config.JIRA_URL}/rest/api/2"
    auth = (config.JIRA_USERNAME, config.JIRA_PASSWORD)
    headers = {
        'Content-Type': 'application/json'
    }
    
    # Build JQL
    jql_parts = []
    
    if project_key:
        jql_parts.append(f"project = {project_key}")
    
    if sprint_id:
        jql_parts.append(f"sprint = {sprint_id}")
    
    if username:
        # Search by displayName
        jql_parts.append(f'assignee = "{username}"')
    
    jql = " AND ".join(jql_parts) if jql_parts else "order by created DESC"
    
    console.print(f"[blue]JQL: {jql}[/blue]")
    
    def sync_get_issues():
        try:
            response = requests.get(
                f"{base_url}/search",
                auth=auth,
                headers=headers,
                params={
                    "jql": jql,
                    "maxResults": 1000,
                    "fields": "key,summary,assignee,status,priority"
                },
                timeout=30,
                verify=False
            )
            
            if response.status_code == 200:
                issues = response.json().get('issues', [])
                return [issue['key'] for issue in issues]
            else:
                console.print(f"[red]Error: {response.status_code} - {response.text}[/red]")
                return []
                
        except Exception as e:
            console.print(f"[red]Error fetching issues: {e}[/red]")
            return []
    
    # Run the sync function in a thread executor
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, sync_get_issues)


async def main():
    """Main execution"""
    
    console.print("\n" + "="*80)
    console.print("[bold blue]Check Task Quality for a Specific User[/bold blue]")
    console.print("="*80 + "\n")
    
    # 1. Select Project (optional)
    console.print("[cyan]1. Select Project (Press Enter to skip):[/cyan]")
    
    projects = await get_projects()
    project_key = None
    
    if projects:
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("#", style="cyan", width=5)
        table.add_column("Project Key", style="green")
        table.add_column("Project Name", style="white")
        
        for idx, project in enumerate(projects, 1):
            table.add_row(
                str(idx),
                project.get('key', 'N/A'),
                project.get('name', 'N/A')
            )
        
        console.print(table)
        
        choice = Prompt.ask(
            "\nProject number (or Enter for all projects)",
            default=""
        )
        
        if choice and choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(projects):
                project_key = projects[idx]['key']
                console.print(f"[green]Selected project: {project_key}[/green]")
    else:
        console.print("[yellow]No projects found or enter project name manually:[/yellow]")
        project_key = Prompt.ask("Project name (or Enter to skip)", default="")
        if not project_key:
            project_key = None
    
    # 2. Select Sprint (optional)
    sprint_id = None
    
    if project_key:
        console.print("\n[cyan]2. Select Sprint (Press Enter to skip):[/cyan]")
        
        sprints = await get_sprints(project_key)
        
        if sprints:
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("#", style="cyan", width=5)
            table.add_column("ID", style="yellow")
            table.add_column("Sprint Name", style="white")
            table.add_column("Status", style="green")
            
            # Show sprints with highlighting for active ones
            for idx, sprint in enumerate(sprints[:30], 1):  # Show up to 30 sprints
                state = sprint.get('state', 'N/A')
                sprint_name = sprint.get('name', 'N/A')
                
                # Highlight active sprint
                if state == 'active':
                    sprint_name = f"[bold green]>>> {sprint_name} <<<[/bold green]"
                    state = "[bold green]ACTIVE[/bold green]"
                elif state == 'future':
                    state = "[blue]FUTURE[/blue]"
                else:
                    state = "[dim]closed[/dim]"
                
                table.add_row(
                    str(idx),
                    str(sprint.get('id', 'N/A')),
                    sprint_name,
                    state
                )
            
            console.print(table)
            
            choice = Prompt.ask(
                "\nSprint number (or Enter for all sprints)",
                default=""
            )
            
            if choice and choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(sprints):
                    sprint_id = sprints[idx]['id']
                    console.print(f"[green]Selected sprint: {sprints[idx]['name']}[/green]")
        else:
            console.print("[yellow]No sprints found or enter sprint number manually:[/yellow]")
            sprint_input = Prompt.ask("Sprint number (or Enter to skip)", default="")
            if sprint_input:
                try:
                    sprint_id = int(sprint_input)
                except:
                    console.print("[red]Invalid sprint number[/red]")
    
    # 3. Select User
    console.print("\n[cyan]3. Select User:[/cyan]")
    
    username = None
    
    if project_key:
        users = await get_users_in_project(project_key)
        
        if users:
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("#", style="cyan", width=5)
            table.add_column("Username", style="green")
            table.add_column("Email", style="white")
            
            user_list = list(users.items())
            for idx, (user, email) in enumerate(user_list, 1):
                table.add_row(str(idx), user, email)
            
            console.print(table)
            
            choice = Prompt.ask(
                "\nUser number (or type username)",
                default=""
            )
            
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(user_list):
                    username = user_list[idx][0]
            else:
                username = choice
        else:
            username = Prompt.ask("Enter username")
    else:
        username = Prompt.ask("Enter username")
    
    if not username:
        console.print("[red]Username is required![/red]")
        return
    
    console.print(f"[green]Selected user: {username}[/green]")
    
    # 4. Fetch Issues
    console.print("\n[blue]Fetching issues...[/blue]")
    
    issue_keys = await get_user_issues(project_key, sprint_id, username)
    
    if not issue_keys:
        console.print("[red]No issues found![/red]")
        return
    
    console.print(f"[green]Found {len(issue_keys)} issues[/green]")
    
    # 5. Check Quality
    console.print("\n[blue]Checking task quality...[/blue]")
    
    checker = IssueQualityChecker()
    quality_checks = []
    
    batch_size = 20
    for i in range(0, len(issue_keys), batch_size):
        batch = issue_keys[i:i + batch_size]
        
        tasks = [checker.check_issue_quality(key) for key in batch]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for issue_key, result in zip(batch, results):
            if isinstance(result, Exception):
                console.print(f"  [red]X[/red] {issue_key}: Error - {result}")
            elif result:
                quality_checks.append(result)
                console.print(f"  [green]OK[/green] {issue_key}: {result.quality_score:.0f}%")
        
        if i + batch_size < len(issue_keys):
            await asyncio.sleep(0.5)
    
    if not quality_checks:
        console.print("[red]No issues were checked![/red]")
        return
    
    # 6. Generate Report
    console.print("\n[blue]Generating report...[/blue]")
    
    user_reports = checker.generate_user_reports(quality_checks)
    
    if not user_reports:
        console.print("[red]No report generated![/red]")
        return
    
    sender = ReportSender()
    
    # Display report
    for report in user_reports:
        sender.display_user_report(report)
    
    # Save report
    save = Prompt.ask(
        "\nDo you want to save the report?",
        choices=["y", "n"],
        default="y"
    )
    
    if save.lower() == 'y':
        csv_file = sender.export_to_csv(user_reports)
        json_file = sender.export_to_json(user_reports)
        text_files = sender.save_all_reports(user_reports)
        
        console.print("\n" + "="*80)
        console.print("[bold green]Reports saved successfully![/bold green]")
        console.print(f"[green]CSV file: {csv_file}[/green]")
        console.print(f"[green]JSON file: {json_file}[/green]")
        console.print(f"[green]{len(text_files)} text reports saved[/green]")
        console.print("="*80)


if __name__ == "__main__":
    asyncio.run(main())

