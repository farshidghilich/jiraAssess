#!/usr/bin/env python3
"""
Issue Quality Checker - بررسی کیفیت تسک‌های جیرا

این ماژول تسک‌های جیرا را بررسی می‌کند و مشکلات کیفی آن‌ها را شناسایی می‌کند.
"""

from jira_client import JiraClient, parse_jira_datetime
from models import IssueQualityCheck, UserIssueReport, WorklogEntry, CommentEntry
from config import Config
import re
import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional
from rich.console import Console
from rich.progress import Progress
import os
import requests
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Disable console output for web app
console = Console(file=open(os.devnull, 'w')
                  if os.getenv('FLASK_ENV') else None)


console = Console()


class IssueQualityChecker:
    """بررسی کیفیت تسک‌های جیرا."""

    def __init__(self):
        self.config = Config()
        self.jira_client = JiraClient(require_openai=False)

        # فیلدهای سفارشی که باید بررسی شوند
        self.dod_field_names = [
            'customfield_10100',  # معمولاً DoD در فیلدهای سفارشی است
            'customfield_10101',
            'dod',
            'definition of done',
            'acceptance criteria'
        ]

        self.reviewer_field_names = [
            'customfield_10400',  # Single Reviewer field
            'customfield_10600',  # Multiple Reviewers field
            'customfield_10200',
            'customfield_10201',
            'reviewer',
            'reviewers',
            'code reviewer'
        ]

    async def get_issue_details(self, issue_key: str) -> Optional[Dict[str, Any]]:
        """دریافت جزئیات کامل یک تسک."""
        url = f"{self.jira_client.base_url}/issue/{issue_key}"

        params = {
            "expand": "renderedFields",
            "fields": "*all"
        }

        def sync_get():
            try:
                response = requests.get(
                    url,
                    auth=self.jira_client.auth,
                    headers=self.jira_client.headers,
                    params=params,
                    timeout=self.config.REQUEST_TIMEOUT,
                    verify=False
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                console.print(
                    f"[red]Error getting issue details {issue_key}: {e}[/red]")
                return None

        # Run sync request in executor
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, sync_get)

    def check_description(self, issue_data: Dict[str, Any]) -> bool:
        """بررسی وجود توضیحات (Description)."""
        description = issue_data.get('fields', {}).get('description')

        if not description:
            return False

        # بررسی فرمت‌های مختلف
        if isinstance(description, str):
            return len(description.strip()) > 10  # حداقل 10 کاراکتر
        elif isinstance(description, dict):
            # فرمت Atlassian Document Format
            content = description.get('content', [])
            if not content:
                return False

            # استخراج متن از محتوا
            text_content = self._extract_text_from_adf(content)
            return len(text_content.strip()) > 10

        return False

    def check_dod(self, issue_data: Dict[str, Any]) -> bool:
        """بررسی وجود Definition of Done."""
        fields = issue_data.get('fields', {})

        # بررسی در توضیحات
        description = fields.get('description', '')
        if isinstance(description, str):
            description_lower = description.lower()
            if any(keyword in description_lower for keyword in ['dod', 'definition of done', 'acceptance criteria']):
                return True
        elif isinstance(description, dict):
            text = self._extract_text_from_adf(description.get('content', []))
            text_lower = text.lower()
            if any(keyword in text_lower for keyword in ['dod', 'definition of done', 'acceptance criteria']):
                return True

        # بررسی فیلدهای سفارشی
        for field_name in self.dod_field_names:
            field_value = fields.get(field_name)
            if field_value:
                if isinstance(field_value, str) and len(field_value.strip()) > 5:
                    return True
                elif isinstance(field_value, dict):
                    text = self._extract_text_from_adf(
                        field_value.get('content', []))
                    if len(text.strip()) > 5:
                        return True

        return False

    def check_reviewer(self, issue_data: Dict[str, Any]) -> bool:
        """بررسی وجود Reviewer."""
        fields = issue_data.get('fields', {})

        # بررسی فیلدهای سفارشی
        for field_name in self.reviewer_field_names:
            field_value = fields.get(field_name)
            if field_value:
                # ممکن است یک کاربر یا لیستی از کاربران باشد
                if isinstance(field_value, dict):
                    # بررسی کلیدهای مختلف برای کاربر
                    if field_value.get('name') or field_value.get('displayName') or field_value.get('accountId'):
                        return True
                elif isinstance(field_value, list) and len(field_value) > 0:
                    # بررسی لیست کاربران
                    for item in field_value:
                        if isinstance(item, dict):
                            if item.get('name') or item.get('displayName') or item.get('accountId'):
                                return True
                        elif isinstance(item, str) and len(item.strip()) > 0:
                            return True
                elif isinstance(field_value, str) and len(field_value.strip()) > 0:
                    return True

        return False

    def check_acceptance_criteria(self, issue_data: Dict[str, Any]) -> bool:
        """بررسی وجود معیارهای پذیرش (Acceptance Criteria)."""
        fields = issue_data.get('fields', {})

        # بررسی در توضیحات
        description = fields.get('description', '')
        if isinstance(description, str):
            description_lower = description.lower()
            if 'acceptance criteria' in description_lower or 'ac:' in description_lower:
                return True
        elif isinstance(description, dict):
            text = self._extract_text_from_adf(description.get('content', []))
            text_lower = text.lower()
            if 'acceptance criteria' in text_lower or 'ac:' in text_lower:
                return True

        return False

    def _extract_text_from_adf(self, content: List[Dict]) -> str:
        """استخراج متن از فرمت Atlassian Document Format."""
        text_parts = []

        for block in content:
            if block.get('type') == 'paragraph':
                for text_block in block.get('content', []):
                    if text_block.get('type') == 'text':
                        text_parts.append(text_block.get('text', ''))
            elif block.get('type') == 'heading':
                for text_block in block.get('content', []):
                    if text_block.get('type') == 'text':
                        text_parts.append(text_block.get('text', ''))
            elif block.get('type') == 'bulletList' or block.get('type') == 'orderedList':
                for item in block.get('content', []):
                    if item.get('type') == 'listItem':
                        for para in item.get('content', []):
                            for text_block in para.get('content', []):
                                if text_block.get('type') == 'text':
                                    text_parts.append(
                                        text_block.get('text', ''))

        return ' '.join(text_parts)

    def _format_time_spent(self, seconds: int) -> str:
        """Format time spent from seconds to human readable format."""
        if seconds == 0:
            return "0m"

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60

        if hours > 0:
            if minutes > 0:
                return f"{hours}h {minutes}m"
            else:
                return f"{hours}h"
        else:
            return f"{minutes}m"

    async def get_issue_worklogs(self, issue_key: str) -> List[WorklogEntry]:
        """Get worklogs for an issue."""
        url = f"{self.jira_client.base_url}/issue/{issue_key}/worklog"

        def sync_get():
            try:
                response = requests.get(
                    url,
                    auth=self.jira_client.auth,
                    headers=self.jira_client.headers,
                    timeout=self.config.REQUEST_TIMEOUT,
                    verify=False
                )
                response.raise_for_status()
                data = response.json()

                worklogs = []
                for worklog in data.get('worklogs', []):
                    author_data = worklog.get('author', {})
                    author = author_data.get('displayName', 'Unknown')

                    time_spent_seconds = worklog.get('timeSpentSeconds', 0)
                    time_spent = worklog.get('timeSpent', '0m')

                    started = parse_jira_datetime(worklog.get('started'))
                    comment = worklog.get('comment', '')

                    worklogs.append(WorklogEntry(
                        author=author,
                        time_spent=time_spent,
                        time_spent_seconds=time_spent_seconds,
                        started=started,
                        comment=comment if comment else None
                    ))

                return worklogs

            except Exception as e:
                console.print(
                    f"[yellow]Warning: Could not fetch worklogs for {issue_key}: {e}[/yellow]")
                return []

        # Run sync request in executor
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, sync_get)

    async def get_issue_comments(self, issue_key: str) -> List[CommentEntry]:
        """Get comments for an issue."""
        url = f"{self.jira_client.base_url}/issue/{issue_key}/comment"

        def sync_get():
            try:
                response = requests.get(
                    url,
                    auth=self.jira_client.auth,
                    headers=self.jira_client.headers,
                    timeout=self.config.REQUEST_TIMEOUT,
                    verify=False
                )
                response.raise_for_status()
                data = response.json()

                comments = []
                for comment in data.get('comments', []):
                    author_data = comment.get('author', {})
                    author = author_data.get('displayName', 'Unknown')

                    body = comment.get('body', '')
                    # Handle ADF format
                    if isinstance(body, dict):
                        body = self._extract_text_from_adf(
                            body.get('content', []))

                    created = parse_jira_datetime(comment.get('created'))
                    updated = parse_jira_datetime(comment.get('updated'))

                    comments.append(CommentEntry(
                        author=author,
                        body=body,
                        created=created,
                        updated=updated if updated != created else None
                    ))

                return comments

            except Exception as e:
                console.print(
                    f"[yellow]Warning: Could not fetch comments for {issue_key}: {e}[/yellow]")
                return []

        # Run sync request in executor
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, sync_get)

    async def check_issue_quality(self, issue_key: str) -> Optional[IssueQualityCheck]:
        """بررسی کیفیت یک تسک."""
        # Get issue details, worklogs, and comments in parallel
        issue_data_task = self.get_issue_details(issue_key)
        worklogs_task = self.get_issue_worklogs(issue_key)
        comments_task = self.get_issue_comments(issue_key)

        issue_data, worklogs, comments = await asyncio.gather(
            issue_data_task, worklogs_task, comments_task,
            return_exceptions=True
        )

        if isinstance(issue_data, Exception) or not issue_data:
            return None

        # Handle exceptions for worklogs and comments
        if isinstance(worklogs, Exception):
            worklogs = []
        if isinstance(comments, Exception):
            comments = []

        fields = issue_data.get('fields', {})

        # بررسی‌های کیفی
        has_description = self.check_description(issue_data)
        has_dod = self.check_dod(issue_data)
        has_reviewer = self.check_reviewer(issue_data)
        has_acceptance_criteria = self.check_acceptance_criteria(issue_data)

        # Extract reviewer names (if any)
        reviewers = []
        fields = issue_data.get('fields', {})
        for field_name in self.reviewer_field_names:
            field_value = fields.get(field_name)
            if not field_value:
                continue
            if isinstance(field_value, dict):
                name = field_value.get('displayName') or field_value.get(
                    'name') or field_value.get('accountId')
                if name:
                    reviewers.append(name)
            elif isinstance(field_value, list):
                for item in field_value:
                    if isinstance(item, dict):
                        name = item.get('displayName') or item.get(
                            'name') or item.get('accountId')
                        if name:
                            reviewers.append(name)
                    elif isinstance(item, str) and item.strip():
                        reviewers.append(item.strip())
            elif isinstance(field_value, str) and field_value.strip():
                reviewers.append(field_value.strip())

        # Deduplicate and normalize
        reviewers = list(dict.fromkeys([r for r in reviewers if r]))

        # شناسایی فیلدهای گمشده
        missing_fields = []
        issues_found = []

        if not has_description:
            missing_fields.append('Description')
            issues_found.append('Description is missing or too short')

        if not has_dod:
            missing_fields.append('Definition of Done')
            issues_found.append('Definition of Done (DoD) is not specified')

        if not has_reviewer:
            missing_fields.append('Reviewer')
            issues_found.append('Reviewer is not assigned')

        if not has_acceptance_criteria:
            missing_fields.append('Acceptance Criteria')
            issues_found.append('Acceptance Criteria is not specified')

        # محاسبه امتیاز کیفیت (0-100)
        quality_score = 100.0
        if not has_description:
            quality_score -= 40  # توضیحات مهم‌ترین بخش است
        if not has_dod:
            quality_score -= 30
        if not has_reviewer:
            quality_score -= 20
        if not has_acceptance_criteria:
            quality_score -= 10

        # دریافت اطلاعات تسک
        assignee_data = fields.get('assignee')
        assignee = assignee_data.get('displayName') if assignee_data else None

        reporter_data = fields.get('reporter')
        reporter = reporter_data.get('displayName') if reporter_data else None

        status_data = fields.get('status')
        status = status_data.get('name') if status_data else 'Unknown'

        priority_data = fields.get('priority')
        priority = priority_data.get('name') if priority_data else None

        created = parse_jira_datetime(fields.get('created'))
        updated = parse_jira_datetime(fields.get('updated'))

        # Calculate total time spent
        total_time_spent = sum(w.time_spent_seconds for w in worklogs)
        total_time_spent_formatted = self._format_time_spent(total_time_spent)

        return IssueQualityCheck(
            issue_key=issue_key,
            issue_summary=fields.get('summary', ''),
            assignee=assignee,
            reporter=reporter,
            status=status,
            priority=priority,
            has_description=has_description,
            has_dod=has_dod,
            has_reviewer=has_reviewer,
            has_acceptance_criteria=has_acceptance_criteria,
            missing_fields=missing_fields,
            quality_score=quality_score,
            issues_found=issues_found,
            created=created,
            updated=updated,
            worklogs=worklogs,
            comments=comments,
            total_time_spent=total_time_spent,
            total_time_spent_formatted=total_time_spent_formatted,
            reviewers=reviewers
        )

    async def check_all_issues(self, issue_keys: Optional[List[str]] = None, batch_size: int = 10) -> List[IssueQualityCheck]:
        """بررسی کیفیت تمام تسک‌ها یا تسک‌های مشخص شده."""

        if issue_keys is None:
            # دریافت تمام تسک‌ها از جیرا
            console.print("[blue]Getting issues from Jira...[/blue]")
            issues = await self.jira_client.get_all_issues()
            issue_keys = [issue['key'] for issue in issues]

        console.print(
            f"[green]Found {len(issue_keys)} issues to check[/green]")

        quality_checks = []

        with Progress() as progress:
            task = progress.add_task(
                "[green]Checking issue quality...", total=len(issue_keys))

            # بررسی موازی به صورت batch
            for i in range(0, len(issue_keys), batch_size):
                batch = issue_keys[i:i + batch_size]

                # اجرای موازی batch
                batch_results = await asyncio.gather(
                    *[self.check_issue_quality(key) for key in batch],
                    return_exceptions=True
                )

                # جمع‌آوری نتایج
                for result in batch_results:
                    if isinstance(result, IssueQualityCheck):
                        quality_checks.append(result)
                    elif isinstance(result, Exception):
                        console.print(
                            f"[yellow]Check error: {result}[/yellow]")

                    progress.update(task, advance=1)

                # تاخیر کوچک بین batch ها
                await asyncio.sleep(0.2)

        console.print(
            f"[green]Completed checking {len(quality_checks)} issues[/green]")
        return quality_checks

    def generate_user_reports(self, quality_checks: List[IssueQualityCheck]) -> List[UserIssueReport]:
        """تولید گزارش برای هر کاربر."""

        # گروه‌بندی تسک‌ها بر اساس assignee
        user_issues = {}

        for check in quality_checks:
            assignee = check.assignee or 'Unassigned'

            if assignee not in user_issues:
                user_issues[assignee] = []

            user_issues[assignee].append(check)

        # تولید گزارش برای هر کاربر
        user_reports = []

        for username, issues in user_issues.items():
            # فقط تسک‌هایی که مشکل دارند
            issues_with_problems = [
                issue for issue in issues if issue.quality_score < 100]

            # محاسبه میانگین امتیاز کیفیت
            if issues:
                overall_quality_score = sum(
                    issue.quality_score for issue in issues) / len(issues)
            else:
                overall_quality_score = 0.0

            # محاسبه کل زمان صرف شده
            total_time_spent = sum(issue.total_time_spent for issue in issues)
            total_time_spent_formatted = self._format_time_spent(
                total_time_spent)

            report = UserIssueReport(
                username=username,
                email=None,  # می‌توان بعداً از API جیرا دریافت کرد
                total_issues=len(issues),
                issues_with_problems=len(issues_with_problems),
                quality_issues=issues_with_problems,
                all_issues=issues,  # همه تسک‌ها (با و بدون مشکل)
                overall_quality_score=overall_quality_score,
                total_time_spent=total_time_spent,
                total_time_spent_formatted=total_time_spent_formatted
            )

            user_reports.append(report)

        return user_reports
