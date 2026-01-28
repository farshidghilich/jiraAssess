#!/usr/bin/env python3
"""
Simple user report - استفاده از داده‌های موجود
"""

import asyncio
import click
from rich.console import Console
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

console = Console()


@click.command()
@click.argument('issue_keys', nargs=-1)
@click.option('--username', '-u', default='کاربر', help='نام کاربر')
def main(issue_keys, username):
    """
    گزارش برای تسک‌های خاص یک کاربر
    
    مثال:
      python get_user_report_simple.py CDO-1 CDO-2 -u "Mohammad Mahdi"
      
      python get_user_report_simple.py DT-183 DT-182 DT-181 -u "Arshia"
    """
    
    if not issue_keys:
        console.print("[red]لطفاً کلیدهای تسک را وارد کنید![/red]")
        console.print("\n[yellow]مثال:[/yellow]")
        console.print("  python get_user_report_simple.py CDO-1 CDO-2 -u \"Mohammad Mahdi\"")
        return
    
    asyncio.run(generate_report(list(issue_keys), username))


async def generate_report(issue_keys, username):
    """تولید گزارش"""
    
    console.print("="*80)
    console.print(f"[bold blue]گزارش کیفیت تسک‌های {username}[/bold blue]")
    console.print("="*80)
    
    console.print(f"\n[blue]بررسی {len(issue_keys)} تسک...[/blue]")
    
    checker = IssueQualityChecker()
    quality_checks = []
    
    for issue_key in issue_keys:
        console.print(f"[cyan]بررسی {issue_key}...[/cyan]")
        try:
            quality_check = await checker.check_issue_quality(issue_key)
            if quality_check:
                quality_checks.append(quality_check)
                console.print(f"  ✓ امتیاز: {quality_check.quality_score:.0f}%")
                if quality_check.issues_found:
                    for issue in quality_check.issues_found:
                        console.print(f"    • {issue}")
        except Exception as e:
            console.print(f"  ✗ خطا: {e}")
        
        await asyncio.sleep(0.1)
    
    if not quality_checks:
        console.print("\n[red]هیچ تسکی بررسی نشد![/red]")
        return
    
    # تولید گزارش
    console.print("\n[blue]تولید گزارش...[/blue]")
    
    user_reports = checker.generate_user_reports(quality_checks)
    sender = ReportSender()
    
    # نمایش
    for report in user_reports:
        console.print("\n" + "="*80)
        console.print(f"[bold green]خلاصه گزارش:[/bold green]")
        console.print(f"  • کاربر: {report.username}")
        console.print(f"  • تعداد تسک‌ها: {report.total_issues}")
        console.print(f"  • تسک‌های دارای مشکل: {report.issues_with_problems}")
        console.print(f"  • امتیاز کیفیت: {report.overall_quality_score:.1f}%")
        console.print("="*80)
        
        sender.display_user_report(report)
        
        # ذخیره
        text_file = sender.save_user_report(report)
        csv_file = sender.export_to_csv([report])
        
        console.print("\n[green]✓ گزارش‌ها ذخیره شد:[/green]")
        console.print(f"  📄 {text_file}")
        console.print(f"  📊 {csv_file}")


if __name__ == "__main__":
    main()

