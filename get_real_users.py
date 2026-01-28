#!/usr/bin/env python3
"""
Get real users from Jira and generate reports
دریافت یوزرهای واقعی از جیرا و تولید گزارش
"""

import asyncio
import httpx
from config import Config
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender
from rich.console import Console

console = Console()

async def get_all_users_from_issues():
    """دریافت لیست یوزرها از طریق تسک‌ها"""
    from jira_client import JiraClient
    
    console.print("[blue]در حال دریافت تسک‌ها از جیرا...[/blue]")
    
    try:
        client = JiraClient(require_openai=False)
        issues = await client.get_all_issues()
        
        if not issues:
            console.print("[red]✗ هیچ تسکی یافت نشد![/red]")
            return {}
        
        console.print(f"[green]✓ تعداد {len(issues)} تسک یافت شد[/green]")
        
        # استخراج یوزرها از تسک‌ها
        users_issues = {}
        
        for issue in issues:
            assignee = issue.get('fields', {}).get('assignee')
            if assignee:
                username = assignee.get('displayName', 'Unknown')
            else:
                username = 'Unassigned'  # تسک‌های بدون assignee
            
            if username not in users_issues:
                users_issues[username] = []
            users_issues[username].append(issue['key'])
        
        console.print(f"[green]✓ تعداد {len(users_issues)} یوزر یافت شد[/green]")
        
        for username, issues_list in list(users_issues.items())[:10]:
            console.print(f"  - {username}: {len(issues_list)} تسک")
        
        if len(users_issues) > 10:
            console.print(f"  ... و {len(users_issues) - 10} یوزر دیگر")
        
        return users_issues
                
    except Exception as e:
        console.print(f"[red]✗ خطا در اتصال: {e}[/red]")
        import traceback
        console.print(f"[red]{traceback.format_exc()}[/red]")
        return {}

async def get_issues_by_user(username):
    """دریافت تسک‌های یک یوزر خاص"""
    config = Config()
    
    base_url = f"{config.JIRA_URL}/rest/api/2"
    headers = {
        'Authorization': f'Bearer {config.JIRA_PERSONAL_ACCESS_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    try:
        async with httpx.AsyncClient(timeout=30, verify=False) as client:
            # جستجوی تسک‌های این یوزر
            jql = f"assignee = {username}"
            response = await client.get(
                f"{base_url}/search",
                headers=headers,
                params={
                    "jql": jql,
                    "maxResults": 100,
                    "fields": "key,summary"
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                issues = data.get('issues', [])
                return [issue['key'] for issue in issues]
            else:
                return []
                
    except Exception as e:
        console.print(f"[yellow]خطا در دریافت تسک‌های {username}: {e}[/yellow]")
        return []

async def main():
    """اجرای اصلی"""
    
    console.print("="*80)
    console.print("[bold blue]دریافت یوزرهای واقعی از جیرا و تولید گزارش[/bold blue]")
    console.print("="*80)
    
    # 1. دریافت یوزرها و تسک‌هایشان
    users_issues = await get_all_users_from_issues()
    
    if not users_issues:
        console.print("\n[red]❌ نتوانستیم به جیرا متصل شویم یا تسکی یافت نشد![/red]")
        console.print("[yellow]لطفاً:[/yellow]")
        console.print("  1. به VPN متصل شوید")
        console.print("  2. آدرس جیرا را بررسی کنید")
        console.print("  3. توکن را بررسی کنید")
        console.print("  4. مطمئن شوید که تسک‌هایی در جیرا وجود دارد")
        return
    
    console.print(f"\n[green]✓ تعداد {len(users_issues)} یوزر با تسک فعال یافت شد[/green]")
    
    # 2. بررسی کیفیت تسک‌ها
    console.print("\n[blue]در حال بررسی کیفیت تسک‌ها...[/blue]")
    
    checker = IssueQualityChecker()
    all_quality_checks = []
    
    # بررسی تسک‌ها به صورت batch (موازی)
    total_issues = sum(len(issues) for issues in users_issues.values())
    console.print(f"[yellow]تعداد کل تسک‌ها برای بررسی: {total_issues}[/yellow]")
    
    batch_size = 20  # تعداد تسک‌ها برای بررسی موازی
    
    for username, issue_keys in users_issues.items():
        console.print(f"\n[cyan]بررسی تسک‌های {username} ({len(issue_keys)} تسک)...[/cyan]")
        
        # بررسی همه تسک‌ها به صورت batch
        for i in range(0, len(issue_keys), batch_size):
            batch = issue_keys[i:i + batch_size]
            
            # بررسی موازی
            tasks = [checker.check_issue_quality(key) for key in batch]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for issue_key, result in zip(batch, results):
                if isinstance(result, Exception):
                    console.print(f"  ✗ {issue_key}: خطا - {result}")
                elif result:
                    all_quality_checks.append(result)
                    console.print(f"  ✓ {issue_key}: {result.quality_score:.0f}%")
            
            # تاخیر کوچک بین batch ها
            if i + batch_size < len(issue_keys):
                await asyncio.sleep(0.5)
    
    if not all_quality_checks:
        console.print("\n[red]هیچ تسکی بررسی نشد![/red]")
        return
    
    # 4. تولید گزارش‌ها
    console.print("\n[blue]تولید گزارش‌ها...[/blue]")
    
    user_reports = checker.generate_user_reports(all_quality_checks)
    sender = ReportSender()
    
    # نمایش خلاصه
    sender.display_summary(user_reports)
    
    # نمایش جزئیات
    for report in user_reports:
        if report.issues_with_problems > 0:
            sender.display_user_report(report)
    
    # ذخیره گزارش‌ها
    console.print("\n[blue]ذخیره گزارش‌ها...[/blue]")
    csv_file = sender.export_to_csv(user_reports)
    json_file = sender.export_to_json(user_reports)
    text_files = sender.save_all_reports(user_reports)
    
    console.print("\n" + "="*80)
    console.print("[bold green]✓ کار تمام شد![/bold green]")
    console.print(f"[green]فایل CSV: {csv_file}[/green]")
    console.print(f"[green]فایل JSON: {json_file}[/green]")
    console.print(f"[green]تعداد {len(text_files)} گزارش متنی ذخیره شد[/green]")
    console.print("="*80)

if __name__ == "__main__":
    asyncio.run(main())

