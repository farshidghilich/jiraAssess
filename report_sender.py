#!/usr/bin/env python3
"""
Report Sender - ارسال گزارش‌های کیفیت تسک به کاربران

این ماژول گزارش‌های کیفیت را به صورت‌های مختلف (ایمیل، فایل، کنسول) ارائه می‌دهد.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from datetime import datetime
from typing import List, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import json
import os

from models import UserIssueReport, IssueQualityCheck

# Disable console output for web app
console = Console(file=open(os.devnull, 'w') if os.getenv('FLASK_ENV') else None)


class ReportSender:
    """ارسال و نمایش گزارش‌های کیفیت."""
    
    def __init__(self, output_dir: str = 'reports'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def display_summary(self, user_reports: List[UserIssueReport]):
        """نمایش خلاصه گزارش‌ها در کنسول."""
        
        console.print("\n" + "="*80)
        console.print(Panel.fit(
            "[bold blue]گزارش کیفیت تسک‌های جیرا[/bold blue]",
            border_style="blue"
        ))
        
        # جدول خلاصه کاربران
        table = Table(title="خلاصه کیفیت تسک‌ها به تفکیک کاربر", show_header=True)
        table.add_column("کاربر", style="cyan", no_wrap=True)
        table.add_column("تعداد کل تسک‌ها", justify="center", style="white")
        table.add_column("تسک‌های دارای مشکل", justify="center", style="yellow")
        table.add_column("امتیاز کیفیت", justify="center", style="green")
        table.add_column("وضعیت", justify="center")
        
        for report in sorted(user_reports, key=lambda x: x.overall_quality_score):
            # تعیین وضعیت بر اساس امتیاز
            if report.overall_quality_score >= 90:
                status = "[green]عالی ✓[/green]"
            elif report.overall_quality_score >= 70:
                status = "[yellow]متوسط ⚠[/yellow]"
            else:
                status = "[red]ضعیف ✗[/red]"
            
            table.add_row(
                report.username,
                str(report.total_issues),
                str(report.issues_with_problems),
                f"{report.overall_quality_score:.1f}%",
                status
            )
        
        console.print(table)
        
        # آمار کلی
        total_issues = sum(r.total_issues for r in user_reports)
        total_problems = sum(r.issues_with_problems for r in user_reports)
        avg_quality = sum(r.overall_quality_score for r in user_reports) / len(user_reports) if user_reports else 0
        
        console.print(f"\n[bold]آمار کلی:[/bold]")
        console.print(f"  • تعداد کل تسک‌ها: {total_issues}")
        console.print(f"  • تسک‌های دارای مشکل: {total_problems} ({total_problems/total_issues*100:.1f}%)")
        console.print(f"  • میانگین امتیاز کیفیت: {avg_quality:.1f}%")
        console.print("="*80 + "\n")
    
    def display_user_report(self, user_report: UserIssueReport):
        """نمایش گزارش جزئی یک کاربر."""
        
        console.print(f"\n[bold cyan]گزارش تسک‌های {user_report.username}[/bold cyan]")
        console.print(f"امتیاز کلی کیفیت: {user_report.overall_quality_score:.1f}%")
        console.print(f"تعداد تسک‌های دارای مشکل: {user_report.issues_with_problems} از {user_report.total_issues}")
        console.print(f"کل زمان صرف شده: {user_report.total_time_spent_formatted}\n")
        
        if not user_report.quality_issues:
            console.print("[green]✓ همه تسک‌ها کامل و بدون مشکل هستند![/green]\n")
            return
        
        # جدول تسک‌های دارای مشکل
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("کلید تسک", style="cyan", no_wrap=True)
        table.add_column("عنوان", style="white", max_width=30)
        table.add_column("امتیاز", justify="center", style="yellow")
        table.add_column("زمان", justify="center", style="green")
        table.add_column("مشکلات", style="red", max_width=40)
        
        for issue in user_report.quality_issues:
            issues_text = "\n".join(f"• {issue}" for issue in issue.issues_found)
            
            table.add_row(
                issue.issue_key,
                issue.issue_summary,
                f"{issue.quality_score:.0f}%",
                issue.total_time_spent_formatted,
                issues_text
            )
        
        console.print(table)
        
        # نمایش همه تسک‌ها (اختیاری)
        if len(user_report.all_issues) > len(user_report.quality_issues):
            console.print(f"\n[bold yellow]همه تسک‌ها ({len(user_report.all_issues)} تسک):[/bold yellow]")
            
            all_table = Table(show_header=True, header_style="bold blue")
            all_table.add_column("کلید تسک", style="cyan", no_wrap=True)
            all_table.add_column("عنوان", style="white", max_width=35)
            all_table.add_column("امتیاز", justify="center", style="yellow")
            all_table.add_column("زمان", justify="center", style="green")
            all_table.add_column("وضعیت", justify="center", style="blue")
            
            for issue in sorted(user_report.all_issues, key=lambda x: x.quality_score):
                # تعیین وضعیت بر اساس امتیاز
                if issue.quality_score == 100:
                    status = "[green]✓ کامل[/green]"
                elif issue.quality_score >= 70:
                    status = "[yellow]⚠ متوسط[/yellow]"
                else:
                    status = "[red]✗ ضعیف[/red]"
                
                all_table.add_row(
                    issue.issue_key,
                    issue.issue_summary,
                    f"{issue.quality_score:.0f}%",
                    issue.total_time_spent_formatted,
                    status
                )
            
            console.print(all_table)
        
        console.print()
    
    def display_issue_details(self, issue: 'IssueQualityCheck'):
        """نمایش جزئیات کامل یک تسک شامل worklogs و comments."""
        
        console.print(f"\n[bold cyan]جزئیات تسک {issue.issue_key}[/bold cyan]")
        console.print(f"[white]عنوان:[/white] {issue.issue_summary}")
        console.print(f"[white]مسئول:[/white] {issue.assignee or 'تعیین نشده'}")
        console.print(f"[white]وضعیت:[/white] {issue.status}")
        console.print(f"[white]امتیاز کیفیت:[/white] {issue.quality_score:.0f}%")
        console.print(f"[white]کل زمان صرف شده:[/white] {issue.total_time_spent_formatted}")
        
        # نمایش مشکلات
        if issue.issues_found:
            console.print(f"\n[red]مشکلات یافت شده:[/red]")
            for problem in issue.issues_found:
                console.print(f"  • {problem}")
        
        # نمایش worklogs
        if issue.worklogs:
            console.print(f"\n[green]Worklogs ({len(issue.worklogs)} مورد):[/green]")
            
            worklog_table = Table(show_header=True, header_style="bold green")
            worklog_table.add_column("نویسنده", style="cyan")
            worklog_table.add_column("زمان", style="yellow")
            worklog_table.add_column("تاریخ", style="blue")
            worklog_table.add_column("توضیحات", style="white", max_width=50)
            
            for worklog in sorted(issue.worklogs, key=lambda x: x.started):
                comment = worklog.comment[:50] + "..." if worklog.comment and len(worklog.comment) > 50 else (worklog.comment or "")
                worklog_table.add_row(
                    worklog.author,
                    worklog.time_spent,
                    worklog.started.strftime("%Y-%m-%d %H:%M"),
                    comment
                )
            
            console.print(worklog_table)
        
        # نمایش comments
        if issue.comments:
            console.print(f"\n[blue]Comments ({len(issue.comments)} مورد):[/blue]")
            
            comment_table = Table(show_header=True, header_style="bold blue")
            comment_table.add_column("نویسنده", style="cyan")
            comment_table.add_column("تاریخ", style="yellow")
            comment_table.add_column("متن", style="white", max_width=60)
            
            for comment in sorted(issue.comments, key=lambda x: x.created):
                body = comment.body[:100] + "..." if len(comment.body) > 100 else comment.body
                comment_table.add_row(
                    comment.author,
                    comment.created.strftime("%Y-%m-%d %H:%M"),
                    body
                )
            
            console.print(comment_table)
        
        console.print()
    
    def generate_text_report(self, user_report: UserIssueReport) -> str:
        """تولید گزارش متنی برای یک کاربر."""
        
        report_lines = []
        report_lines.append("="*80)
        report_lines.append(f"گزارش کیفیت تسک‌های جیرا - {user_report.username}")
        report_lines.append(f"تاریخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("="*80)
        report_lines.append("")
        
        report_lines.append(f"امتیاز کلی کیفیت: {user_report.overall_quality_score:.1f}%")
        report_lines.append(f"تعداد کل تسک‌ها: {user_report.total_issues}")
        report_lines.append(f"تسک‌های دارای مشکل: {user_report.issues_with_problems}")
        report_lines.append("")
        
        if not user_report.quality_issues:
            report_lines.append("✓ همه تسک‌ها کامل و بدون مشکل هستند!")
        else:
            report_lines.append("تسک‌های نیازمند بهبود:")
            report_lines.append("-"*80)
            
            for i, issue in enumerate(user_report.quality_issues, 1):
                report_lines.append(f"\n{i}. {issue.issue_key}: {issue.issue_summary}")
                report_lines.append(f"   امتیاز کیفیت: {issue.quality_score:.0f}%")
                report_lines.append(f"   وضعیت: {issue.status}")
                
                if issue.issues_found:
                    report_lines.append("   مشکلات:")
                    for problem in issue.issues_found:
                        report_lines.append(f"     • {problem}")
                
                if issue.missing_fields:
                    report_lines.append(f"   فیلدهای گمشده: {', '.join(issue.missing_fields)}")
        
        report_lines.append("")
        report_lines.append("="*80)
        report_lines.append("توصیه‌ها:")
        report_lines.append("1. برای هر تسک، توضیحات کامل و واضحی بنویسید")
        report_lines.append("2. تعریف انجام شده (DoD) را برای هر تسک مشخص کنید")
        report_lines.append("3. بازبین (Reviewer) را برای تسک‌ها تعیین کنید")
        report_lines.append("4. معیارهای پذیرش (Acceptance Criteria) را مشخص کنید")
        report_lines.append("="*80)
        
        return "\n".join(report_lines)
    
    def save_user_report(self, user_report: UserIssueReport) -> Path:
        """ذخیره گزارش یک کاربر در فایل."""
        
        # نام فایل امن
        safe_username = "".join(c if c.isalnum() or c in ('-', '_') else '_' for c in user_report.username)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"quality_report_{safe_username}_{timestamp}.txt"
        filepath = self.output_dir / filename
        
        report_text = self.generate_text_report(user_report)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        console.print(f"[green]گزارش ذخیره شد: {filepath}[/green]")
        return filepath
    
    def save_all_reports(self, user_reports: List[UserIssueReport]) -> List[Path]:
        """ذخیره گزارش همه کاربران."""
        
        saved_files = []
        
        for user_report in user_reports:
            if user_report.issues_with_problems > 0:  # فقط کاربرانی که مشکل دارند
                filepath = self.save_user_report(user_report)
                saved_files.append(filepath)
        
        console.print(f"[green]تعداد {len(saved_files)} گزارش ذخیره شد[/green]")
        return saved_files
    
    def export_to_json(self, user_reports: List[UserIssueReport]) -> Path:
        """خروجی JSON از گزارش‌ها."""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"quality_reports_{timestamp}.json"
        filepath = self.output_dir / filename
        
        # تبدیل به دیکشنری
        reports_data = []
        for report in user_reports:
            report_dict = report.model_dump()
            # تبدیل datetime به string
            for issue in report_dict['quality_issues']:
                issue['created'] = issue['created'].isoformat()
                issue['updated'] = issue['updated'].isoformat()
            reports_data.append(report_dict)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(reports_data, f, ensure_ascii=False, indent=2)
        
        console.print(f"[green]گزارش JSON ذخیره شد: {filepath}[/green]")
        return filepath
    
    def export_to_csv(self, user_reports: List[UserIssueReport]) -> Path:
        """خروجی CSV از گزارش‌ها."""
        
        import csv
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"quality_reports_{timestamp}.csv"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            
            # هدر
            writer.writerow([
                'کاربر', 'کلید تسک', 'عنوان تسک', 'وضعیت', 'اولویت',
                'امتیاز کیفیت', 'توضیحات دارد', 'DoD دارد', 'Reviewer دارد',
                'Acceptance Criteria دارد', 'فیلدهای گمشده', 'مشکلات'
            ])
            
            # داده‌ها
            for report in user_reports:
                for issue in report.quality_issues:
                    writer.writerow([
                        report.username,
                        issue.issue_key,
                        issue.issue_summary,
                        issue.status,
                        issue.priority or '',
                        f"{issue.quality_score:.1f}",
                        'بله' if issue.has_description else 'خیر',
                        'بله' if issue.has_dod else 'خیر',
                        'بله' if issue.has_reviewer else 'خیر',
                        'بله' if issue.has_acceptance_criteria else 'خیر',
                        ', '.join(issue.missing_fields),
                        ' | '.join(issue.issues_found)
                    ])
        
        console.print(f"[green]CSV report saved: {filepath}[/green]")
        return filepath
    
    def send_email_report(self, user_report: UserIssueReport, 
                         smtp_server: str, smtp_port: int,
                         sender_email: str, sender_password: str) -> bool:
        """ارسال گزارش از طریق ایمیل."""
        
        if not user_report.email:
            console.print(f"[yellow]ایمیل برای {user_report.username} موجود نیست[/yellow]")
            return False
        
        try:
            # ساخت پیام
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f'گزارش کیفیت تسک‌های جیرا - {user_report.username}'
            msg['From'] = sender_email
            msg['To'] = user_report.email
            
            # محتوای متنی
            text_content = self.generate_text_report(user_report)
            
            # محتوای HTML
            html_content = self._generate_html_report(user_report)
            
            # افزودن محتوا
            part1 = MIMEText(text_content, 'plain', 'utf-8')
            part2 = MIMEText(html_content, 'html', 'utf-8')
            msg.attach(part1)
            msg.attach(part2)
            
            # ارسال ایمیل
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(msg)
            
            console.print(f"[green]ایمیل برای {user_report.username} ارسال شد[/green]")
            return True
            
        except Exception as e:
            console.print(f"[red]خطا در ارسال ایمیل برای {user_report.username}: {e}[/red]")
            return False
    
    def _generate_html_report(self, user_report: UserIssueReport) -> str:
        """تولید گزارش HTML برای ایمیل."""
        
        html = f"""
        <html dir="rtl">
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Tahoma, Arial, sans-serif; direction: rtl; }}
                .header {{ background-color: #0052CC; color: white; padding: 20px; text-align: center; }}
                .summary {{ background-color: #f4f5f7; padding: 15px; margin: 20px 0; border-radius: 5px; }}
                .issue {{ border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }}
                .issue-header {{ font-weight: bold; color: #0052CC; margin-bottom: 10px; }}
                .problem {{ color: #DE350B; margin: 5px 0; }}
                .score {{ font-size: 24px; font-weight: bold; }}
                .good {{ color: #36B37E; }}
                .warning {{ color: #FFAB00; }}
                .bad {{ color: #DE350B; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>گزارش کیفیت تسک‌های جیرا</h1>
                <p>{user_report.username}</p>
            </div>
            
            <div class="summary">
                <h2>خلاصه گزارش</h2>
                <p><strong>امتیاز کلی کیفیت:</strong> 
                    <span class="score {'good' if user_report.overall_quality_score >= 90 else 'warning' if user_report.overall_quality_score >= 70 else 'bad'}">
                        {user_report.overall_quality_score:.1f}%
                    </span>
                </p>
                <p><strong>تعداد کل تسک‌ها:</strong> {user_report.total_issues}</p>
                <p><strong>تسک‌های دارای مشکل:</strong> {user_report.issues_with_problems}</p>
            </div>
        """
        
        if user_report.quality_issues:
            html += "<h2>تسک‌های نیازمند بهبود:</h2>"
            
            for issue in user_report.quality_issues:
                html += f"""
                <div class="issue">
                    <div class="issue-header">{issue.issue_key}: {issue.issue_summary}</div>
                    <p><strong>امتیاز کیفیت:</strong> {issue.quality_score:.0f}%</p>
                    <p><strong>وضعیت:</strong> {issue.status}</p>
                """
                
                if issue.issues_found:
                    html += "<p><strong>مشکلات:</strong></p><ul>"
                    for problem in issue.issues_found:
                        html += f'<li class="problem">{problem}</li>'
                    html += "</ul>"
                
                html += "</div>"
        else:
            html += '<div class="summary" style="background-color: #E3FCEF;"><p>✓ همه تسک‌ها کامل و بدون مشکل هستند!</p></div>'
        
        html += """
            <div class="summary">
                <h3>توصیه‌ها:</h3>
                <ul>
                    <li>برای هر تسک، توضیحات کامل و واضحی بنویسید</li>
                    <li>تعریف انجام شده (DoD) را برای هر تسک مشخص کنید</li>
                    <li>بازبین (Reviewer) را برای تسک‌ها تعیین کنید</li>
                    <li>معیارهای پذیرش (Acceptance Criteria) را مشخص کنید</li>
                </ul>
            </div>
        </body>
        </html>
        """
        
        return html

