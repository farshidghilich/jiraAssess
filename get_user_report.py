#!/usr/bin/env python3
"""
Get report for a specific user
دریافت گزارش برای یک کاربر خاص
"""

import asyncio
import click
from rich.console import Console
from rich.prompt import Prompt

from jira_client import JiraClient
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

console = Console()


async def get_user_issues(username: str):
    """دریافت تسک‌های یک کاربر خاص"""
    console.print(f"[blue]در حال دریافت تسک‌های {username}...[/blue]")
    
    try:
        client = JiraClient(require_openai=False)
        
        # دریافت همه تسک‌ها
        issues = await client.get_all_issues()
        
        if not issues:
            console.print("[red]✗ هیچ تسکی یافت نشد![/red]")
            return []
        
        # فیلتر تسک‌های این کاربر
        user_issues = []
        for issue in issues:
            assignee = issue.get('fields', {}).get('assignee')
            if assignee:
                display_name = assignee.get('displayName', '')
                if username.lower() in display_name.lower():
                    user_issues.append(issue['key'])
        
        console.print(f"[green]✓ تعداد {len(user_issues)} تسک برای {username} یافت شد[/green]")
        return user_issues
        
    except Exception as e:
        console.print(f"[red]✗ خطا: {e}[/red]")
        return []


async def generate_user_report(username: str, save_files: bool = True, show_details: bool = True):
    """تولید گزارش برای یک کاربر"""
    
    console.print("="*80)
    console.print(f"[bold blue]گزارش کیفیت تسک‌های {username}[/bold blue]")
    console.print("="*80)
    
    # 1. دریافت تسک‌های کاربر
    issue_keys = await get_user_issues(username)
    
    if not issue_keys:
        console.print(f"\n[yellow]هیچ تسکی برای {username} یافت نشد![/yellow]")
        return
    
    # 2. بررسی کیفیت تسک‌ها
    console.print(f"\n[blue]در حال بررسی کیفیت {len(issue_keys)} تسک...[/blue]")
    
    checker = IssueQualityChecker()
    quality_checks = []
    
    for issue_key in issue_keys:
        try:
            quality_check = await checker.check_issue_quality(issue_key)
            if quality_check:
                quality_checks.append(quality_check)
                console.print(f"  ✓ {issue_key}: {quality_check.quality_score:.0f}%")
        except Exception as e:
            console.print(f"  ✗ {issue_key}: خطا")
        
        await asyncio.sleep(0.1)
    
    if not quality_checks:
        console.print("\n[red]هیچ تسکی بررسی نشد![/red]")
        return
    
    # 3. تولید گزارش
    console.print("\n[blue]تولید گزارش...[/blue]")
    
    user_reports = checker.generate_user_reports(quality_checks)
    
    if not user_reports:
        console.print("[red]خطا در تولید گزارش![/red]")
        return
    
    # 4. نمایش گزارش
    sender = ReportSender()
    
    for report in user_reports:
        # نمایش خلاصه
        console.print("\n" + "="*80)
        console.print(f"[bold cyan]خلاصه گزارش {report.username}:[/bold cyan]")
        console.print(f"  • تعداد کل تسک‌ها: {report.total_issues}")
        console.print(f"  • تسک‌های دارای مشکل: {report.issues_with_problems}")
        console.print(f"  • امتیاز کیفیت: {report.overall_quality_score:.1f}%")
        
        # رنگ‌بندی
        if report.overall_quality_score >= 90:
            console.print(f"  • وضعیت: [green]عالی ✓[/green]")
        elif report.overall_quality_score >= 70:
            console.print(f"  • وضعیت: [yellow]متوسط ⚠[/yellow]")
        else:
            console.print(f"  • وضعیت: [red]ضعیف ✗[/red]")
        
        console.print("="*80)
        
        # نمایش جزئیات
        if show_details:
            sender.display_user_report(report)
        
        # ذخیره فایل‌ها
        if save_files:
            console.print("\n[blue]ذخیره گزارش‌ها...[/blue]")
            
            # گزارش متنی
            text_file = sender.save_user_report(report)
            
            # CSV (فقط این کاربر)
            csv_file = sender.export_to_csv([report])
            
            # JSON (فقط این کاربر)
            json_file = sender.export_to_json([report])
            
            console.print("\n[green]✓ فایل‌های ذخیره شده:[/green]")
            console.print(f"  📄 متن: {text_file}")
            console.print(f"  📊 CSV: {csv_file}")
            console.print(f"  📦 JSON: {json_file}")


@click.command()
@click.option('--username', '-u', help='نام کاربر (مثال: "Mohammad Mahdi")')
@click.option('--no-save', is_flag=True, help='فقط نمایش، بدون ذخیره فایل')
@click.option('--no-details', is_flag=True, help='فقط خلاصه، بدون جزئیات')
def main(username, no_save, no_details):
    """
    دریافت گزارش کیفیت برای یک کاربر خاص
    
    مثال‌ها:
    
      python get_user_report.py --username "Mohammad Mahdi"
      
      python get_user_report.py -u "Arshia"
      
      python get_user_report.py -u "Arman" --no-save
    """
    
    # اگر username داده نشده، از کاربر بپرس
    if not username:
        console.print("[yellow]لطفاً نام کاربر را وارد کنید:[/yellow]")
        console.print("مثال: Mohammad Mahdi, Arshia, Arman")
        username = Prompt.ask("نام کاربر")
    
    # اجرا
    asyncio.run(generate_user_report(
        username=username,
        save_files=not no_save,
        show_details=not no_details
    ))


if __name__ == "__main__":
    main()

