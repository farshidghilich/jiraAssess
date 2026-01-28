#!/usr/bin/env python3
"""
Check Issues - بررسی کیفیت تسک‌های جیرا

اسکریپت اصلی برای بررسی کیفیت تسک‌های جیرا و ارسال گزارش به کاربران.

استفاده:
    python check_issues.py                          # بررسی همه تسک‌ها
    python check_issues.py --issues PROJ-123,PROJ-456  # بررسی تسک‌های خاص
    python check_issues.py --export-csv             # خروجی CSV
    python check_issues.py --export-json            # خروجی JSON
    python check_issues.py --send-email             # ارسال ایمیل به کاربران
"""

import asyncio
import click
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from config import Config
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

console = Console()


@click.command()
@click.option('--issues', '-i', help='لیست کلیدهای تسک (جدا شده با کاما) - مثال: PROJ-123,PROJ-456')
@click.option('--output-dir', '-o', default='reports', help='مسیر ذخیره گزارش‌ها')
@click.option('--export-csv', is_flag=True, help='خروجی CSV')
@click.option('--export-json', is_flag=True, help='خروجی JSON')
@click.option('--save-reports', is_flag=True, help='ذخیره گزارش‌های متنی برای هر کاربر')
@click.option('--send-email', is_flag=True, help='ارسال گزارش از طریق ایمیل')
@click.option('--smtp-server', default='smtp.gmail.com', help='سرور SMTP برای ارسال ایمیل')
@click.option('--smtp-port', default=587, help='پورت SMTP')
@click.option('--sender-email', help='ایمیل فرستنده')
@click.option('--sender-password', help='رمز عبور ایمیل فرستنده')
@click.option('--min-quality', default=0, type=float, help='حداقل امتیاز کیفیت برای نمایش (0-100)')
@click.option('--batch-size', default=10, type=int, help='تعداد تسک‌ها برای بررسی موازی (پیش‌فرض: 10)')
@click.option('--verbose', '-v', is_flag=True, help='نمایش جزئیات بیشتر')
def main(issues, output_dir, export_csv, export_json, save_reports, send_email,
         smtp_server, smtp_port, sender_email, sender_password, min_quality, batch_size, verbose):
    """
    ابزار بررسی کیفیت تسک‌های جیرا
    
    این ابزار تسک‌های جیرا را بررسی کرده و مشکلات کیفی آن‌ها را شناسایی می‌کند:
    - نداشتن Description
    - نداشتن DoD (Definition of Done)
    - نداشتن Reviewer
    - نداشتن Acceptance Criteria
    """
    
    console.print(Panel.fit(
        "[bold blue]ابزار بررسی کیفیت تسک‌های جیرا[/bold blue]\n"
        "شناسایی تسک‌های ناقص و ارسال گزارش به کاربران",
        border_style="blue"
    ))
    
    try:
        # اجرای بررسی
        asyncio.run(run_quality_check(
            issues=issues,
            output_dir=output_dir,
            export_csv=export_csv,
            export_json=export_json,
            save_reports=save_reports,
            send_email=send_email,
            smtp_server=smtp_server,
            smtp_port=smtp_port,
            sender_email=sender_email,
            sender_password=sender_password,
            min_quality=min_quality,
            batch_size=batch_size,
            verbose=verbose
        ))
        
    except KeyboardInterrupt:
        console.print("\n[yellow]بررسی توسط کاربر متوقف شد[/yellow]")
    except Exception as e:
        console.print(f"\n[red]خطا: {e}[/red]")
        if verbose:
            import traceback
            console.print(f"[red]{traceback.format_exc()}[/red]")


async def run_quality_check(issues, output_dir, export_csv, export_json, save_reports,
                           send_email, smtp_server, smtp_port, sender_email, sender_password,
                           min_quality, batch_size, verbose):
    """اجرای فرآیند بررسی کیفیت."""
    
    # مرحله 1: راه‌اندازی
    console.print("\n[green]مرحله 1: راه‌اندازی...[/green]")
    
    try:
        config = Config()
        config.validate(require_openai=False)  # OpenAI not required for quality checking
    except Exception as e:
        console.print(f"[red]خطا در تنظیمات: {e}[/red]")
        console.print("[yellow]لطفاً فایل .env را بررسی کنید[/yellow]")
        return
    
    checker = IssueQualityChecker()
    report_sender = ReportSender(output_dir)
    
    # نمایش تنظیمات
    console.print(f"[cyan]URL جیرا: {config.JIRA_URL}[/cyan]")
    
    project_filter = config.get_project_filter()
    if project_filter:
        console.print(f"[cyan]فیلتر پروژه: {', '.join(project_filter)}[/cyan]")
    
    start_date, end_date = config.get_date_filter()
    if start_date or end_date:
        date_range = f"{start_date.strftime('%Y-%m-%d') if start_date else 'همه'} تا {end_date.strftime('%Y-%m-%d') if end_date else 'همه'}"
        console.print(f"[cyan]بازه زمانی: {date_range}[/cyan]")
    
    # مرحله 2: دریافت و بررسی تسک‌ها
    console.print("\n[blue]مرحله 2: دریافت و بررسی تسک‌ها...[/blue]")
    
    # تبدیل لیست تسک‌ها
    issue_keys = None
    if issues:
        issue_keys = [key.strip() for key in issues.split(',')]
        console.print(f"[cyan]بررسی {len(issue_keys)} تسک مشخص شده[/cyan]")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("در حال بررسی تسک‌ها...", total=None)
        
        quality_checks = await checker.check_all_issues(issue_keys, batch_size=batch_size)
        
        progress.update(task, description="بررسی کامل شد!")
    
    if not quality_checks:
        console.print("[red]هیچ تسکی برای بررسی یافت نشد![/red]")
        return
    
    console.print(f"[green]تعداد {len(quality_checks)} تسک بررسی شد[/green]")
    
    # فیلتر بر اساس حداقل امتیاز کیفیت
    if min_quality > 0:
        quality_checks = [qc for qc in quality_checks if qc.quality_score < min_quality]
        console.print(f"[yellow]تعداد {len(quality_checks)} تسک با امتیاز کمتر از {min_quality} یافت شد[/yellow]")
    
    # مرحله 3: تولید گزارش‌ها
    console.print("\n[blue]مرحله 3: تولید گزارش‌ها...[/blue]")
    
    user_reports = checker.generate_user_reports(quality_checks)
    console.print(f"[green]گزارش برای {len(user_reports)} کاربر تولید شد[/green]")
    
    # مرحله 4: نمایش خلاصه
    console.print("\n[blue]مرحله 4: نمایش خلاصه گزارش‌ها...[/blue]")
    report_sender.display_summary(user_reports)
    
    # نمایش جزئیات هر کاربر در حالت verbose
    if verbose:
        for user_report in user_reports:
            if user_report.issues_with_problems > 0:
                report_sender.display_user_report(user_report)
    
    # مرحله 5: خروجی‌ها
    if export_csv or export_json or save_reports:
        console.print("\n[blue]مرحله 5: ذخیره گزارش‌ها...[/blue]")
        
        if export_csv:
            report_sender.export_to_csv(user_reports)
        
        if export_json:
            report_sender.export_to_json(user_reports)
        
        if save_reports:
            report_sender.save_all_reports(user_reports)
    
    # مرحله 6: ارسال ایمیل
    if send_email:
        console.print("\n[blue]مرحله 6: ارسال ایمیل‌ها...[/blue]")
        
        if not sender_email or not sender_password:
            console.print("[red]برای ارسال ایمیل، باید sender-email و sender-password را مشخص کنید[/red]")
        else:
            sent_count = 0
            for user_report in user_reports:
                if user_report.issues_with_problems > 0:
                    if report_sender.send_email_report(
                        user_report, smtp_server, smtp_port,
                        sender_email, sender_password
                    ):
                        sent_count += 1
            
            console.print(f"[green]تعداد {sent_count} ایمیل ارسال شد[/green]")
    
    # خلاصه نهایی
    console.print("\n" + "="*80)
    console.print("[bold green]بررسی کامل شد![/bold green]")
    
    total_issues = sum(r.total_issues for r in user_reports)
    total_problems = sum(r.issues_with_problems for r in user_reports)
    
    console.print(f"[green]تعداد کل تسک‌های بررسی شده: {total_issues}[/green]")
    console.print(f"[yellow]تسک‌های دارای مشکل: {total_problems}[/yellow]")
    
    if total_problems > 0:
        console.print(f"[yellow]نرخ مشکلات: {total_problems/total_issues*100:.1f}%[/yellow]")
    
    if export_csv or export_json or save_reports:
        console.print(f"[green]گزارش‌ها در مسیر '{output_dir}' ذخیره شدند[/green]")
    
    console.print("="*80 + "\n")
    
    # نمایش توصیه‌ها
    if total_problems > 0:
        console.print(Panel(
            "[bold yellow]توصیه‌ها:[/bold yellow]\n\n"
            "1. از گزینه --save-reports برای ذخیره گزارش‌های جداگانه هر کاربر استفاده کنید\n"
            "2. از گزینه --export-csv برای تحلیل داده‌ها در Excel استفاده کنید\n"
            "3. از گزینه --send-email برای ارسال خودکار گزارش‌ها استفاده کنید\n"
            "4. از گزینه -v برای مشاهده جزئیات بیشتر استفاده کنید",
            title="راهنما",
            border_style="yellow"
        ))


if __name__ == "__main__":
    main()

