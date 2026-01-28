#!/usr/bin/env python3
"""
Interactive User Report - انتخاب یوزر و دریافت گزارش
"""

import asyncio
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, IntPrompt
from rich.panel import Panel

from jira_client import JiraClient
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

console = Console()


async def get_all_users_with_issues():
    """دریافت لیست یوزرها و تسک‌هایشان"""
    
    console.print("[blue]در حال دریافت تسک‌ها از جیرا...[/blue]")
    
    try:
        client = JiraClient(require_openai=False)
        issues = await client.get_all_issues()
        
        if not issues:
            return {}
        
        console.print(f"[green]✓ تعداد {len(issues)} تسک یافت شد[/green]")
        
        # گروه‌بندی بر اساس یوزر
        users = {}
        
        for issue in issues:
            assignee = issue.get('fields', {}).get('assignee')
            if assignee:
                username = assignee.get('displayName', 'Unknown')
                email = assignee.get('emailAddress', 'N/A')
                
                if username not in users:
                    users[username] = {
                        'email': email,
                        'issues': []
                    }
                users[username]['issues'].append(issue['key'])
        
        return users
        
    except Exception as e:
        console.print(f"[red]✗ خطا: {e}[/red]")
        return {}


def display_users_table(users):
    """نمایش جدول یوزرها"""
    
    table = Table(title="لیست یوزرها و تسک‌ها", show_header=True, header_style="bold magenta")
    table.add_column("#", style="cyan", width=5)
    table.add_column("نام کاربر", style="green", width=30)
    table.add_column("ایمیل", style="yellow", width=35)
    table.add_column("تعداد تسک‌ها", justify="center", style="white", width=15)
    
    for idx, (username, data) in enumerate(users.items(), 1):
        table.add_row(
            str(idx),
            username,
            data['email'],
            str(len(data['issues']))
        )
    
    console.print(table)


async def generate_user_report(username, issue_keys):
    """تولید گزارش برای یک یوزر"""
    
    console.print("\n" + "="*80)
    console.print(f"[bold blue]در حال تولید گزارش برای {username}...[/bold blue]")
    console.print("="*80)
    
    console.print(f"\n[blue]بررسی {len(issue_keys)} تسک...[/blue]")
    
    checker = IssueQualityChecker()
    quality_checks = []
    
    # نمایش progress
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:
        
        task = progress.add_task(f"بررسی تسک‌ها...", total=len(issue_keys))
        
        for issue_key in issue_keys:
            try:
                quality_check = await checker.check_issue_quality(issue_key)
                if quality_check:
                    quality_checks.append(quality_check)
                progress.update(task, advance=1)
            except Exception as e:
                progress.update(task, advance=1)
            
            await asyncio.sleep(0.05)
    
    if not quality_checks:
        console.print("\n[red]هیچ تسکی بررسی نشد![/red]")
        return None
    
    console.print(f"[green]✓ تعداد {len(quality_checks)} تسک بررسی شد[/green]")
    
    # تولید گزارش
    user_reports = checker.generate_user_reports(quality_checks)
    
    if not user_reports:
        return None
    
    return user_reports[0]


async def main():
    """اجرای اصلی"""
    
    console.print(Panel.fit(
        "[bold blue]ابزار انتخاب یوزر و دریافت گزارش[/bold blue]\n"
        "User Selection & Report Generator",
        border_style="blue"
    ))
    
    # مرحله 1: دریافت لیست یوزرها
    console.print("\n[bold]مرحله 1: دریافت لیست یوزرها[/bold]")
    users = await get_all_users_with_issues()
    
    if not users:
        console.print("\n[red]❌ خطا در اتصال به جیرا یا هیچ یوزری یافت نشد![/red]")
        console.print("\n[yellow]لطفاً:[/yellow]")
        console.print("  1. به VPN متصل شوید")
        console.print("  2. آدرس جیرا را بررسی کنید: https://jira.bz91.ir")
        console.print("  3. توکن را بررسی کنید")
        return
    
    # مرحله 2: نمایش جدول یوزرها
    console.print(f"\n[green]✓ تعداد {len(users)} یوزر یافت شد[/green]\n")
    display_users_table(users)
    
    # مرحله 3: انتخاب یوزر
    console.print("\n[bold]مرحله 2: انتخاب یوزر[/bold]")
    
    users_list = list(users.items())
    
    while True:
        try:
            choice = IntPrompt.ask(
                f"شماره یوزر را وارد کنید (1-{len(users_list)}) یا 0 برای خروج",
                default=1
            )
            
            if choice == 0:
                console.print("[yellow]خروج...[/yellow]")
                return
            
            if 1 <= choice <= len(users_list):
                break
            else:
                console.print(f"[red]لطفاً عددی بین 1 تا {len(users_list)} وارد کنید![/red]")
        except:
            console.print("[red]ورودی نامعتبر![/red]")
    
    selected_username, selected_data = users_list[choice - 1]
    
    console.print(f"\n[green]✓ یوزر انتخاب شده: {selected_username}[/green]")
    console.print(f"[cyan]  تعداد تسک‌ها: {len(selected_data['issues'])}[/cyan]")
    
    # مرحله 4: تولید گزارش
    console.print("\n[bold]مرحله 3: تولید گزارش[/bold]")
    
    report = await generate_user_report(selected_username, selected_data['issues'])
    
    if not report:
        console.print("[red]خطا در تولید گزارش![/red]")
        return
    
    # مرحله 5: نمایش گزارش
    console.print("\n[bold]مرحله 4: نمایش گزارش[/bold]")
    
    sender = ReportSender()
    
    # خلاصه
    console.print("\n" + "="*80)
    console.print(f"[bold cyan]خلاصه گزارش {report.username}:[/bold cyan]")
    console.print(f"  • تعداد کل تسک‌ها: {report.total_issues}")
    console.print(f"  • تسک‌های دارای مشکل: {report.issues_with_problems}")
    console.print(f"  • امتیاز کیفیت: {report.overall_quality_score:.1f}%")
    
    if report.overall_quality_score >= 90:
        console.print(f"  • وضعیت: [green]عالی ✓[/green]")
    elif report.overall_quality_score >= 70:
        console.print(f"  • وضعیت: [yellow]متوسط ⚠[/yellow]")
    else:
        console.print(f"  • وضعیت: [red]ضعیف ✗[/red]")
    
    console.print("="*80)
    
    # جزئیات
    if report.issues_with_problems > 0:
        sender.display_user_report(report)
    
    # مرحله 6: ذخیره گزارش‌ها
    console.print("\n[bold]مرحله 5: ذخیره گزارش‌ها[/bold]")
    
    save = Prompt.ask(
        "آیا می‌خواهید گزارش‌ها را ذخیره کنید؟",
        choices=["y", "n"],
        default="y"
    )
    
    if save.lower() == 'y':
        console.print("\n[blue]در حال ذخیره...[/blue]")
        
        # ذخیره فایل‌ها
        text_file = sender.save_user_report(report)
        csv_file = sender.export_to_csv([report])
        json_file = sender.export_to_json([report])
        
        console.print("\n[green]✓ گزارش‌ها با موفقیت ذخیره شدند:[/green]")
        console.print(f"  📄 متن: {text_file}")
        console.print(f"  📊 CSV: {csv_file}")
        console.print(f"  📦 JSON: {json_file}")
    
    # ادامه؟
    console.print("\n" + "="*80)
    another = Prompt.ask(
        "آیا می‌خواهید گزارش یوزر دیگری را ببینید؟",
        choices=["y", "n"],
        default="n"
    )
    
    if another.lower() == 'y':
        console.print("\n")
        await main()  # اجرای مجدد
    else:
        console.print("\n[bold green]✓ تمام![/bold green]")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[yellow]متوقف شد توسط کاربر[/yellow]")
    except Exception as e:
        console.print(f"\n[red]خطا: {e}[/red]")

