#!/usr/bin/env python3
"""
گزارش سریع - بدون نیاز به اتصال جیرا
استفاده: python quick_report.py [شماره_یوزر]
"""

import json
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table

console = Console()


def find_latest_json():
    """پیدا کردن آخرین فایل JSON"""
    reports_dir = Path('reports')
    if not reports_dir.exists():
        return None
    
    json_files = list(reports_dir.glob('quality_reports_*.json'))
    if not json_files:
        return None
    
    latest = max(json_files, key=lambda p: p.stat().st_mtime)
    return latest


def load_reports(json_file):
    """بارگذاری گزارش‌ها از JSON"""
    with open(json_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def display_users_list(reports):
    """نمایش لیست یوزرها"""
    table = Table(title="لیست یوزرها", show_header=True, header_style="bold magenta")
    table.add_column("#", style="cyan", width=5)
    table.add_column("نام کاربر", style="green", width=30)
    table.add_column("تعداد تسک‌ها", justify="center", style="white", width=15)
    table.add_column("تسک‌های دارای مشکل", justify="center", style="yellow", width=20)
    table.add_column("امتیاز کیفیت", justify="center", style="blue", width=15)
    table.add_column("وضعیت", justify="center", width=10)
    
    for idx, report in enumerate(reports, 1):
        score = report['overall_quality_score']
        
        if score >= 90:
            status = "[green]عالی ✓[/green]"
        elif score >= 70:
            status = "[yellow]متوسط ⚠[/yellow]"
        else:
            status = "[red]ضعیف ✗[/red]"
        
        table.add_row(
            str(idx),
            report['username'],
            str(report['total_issues']),
            str(report['issues_with_problems']),
            f"{score:.1f}%",
            status
        )
    
    console.print(table)
    console.print(f"\n[cyan]برای دیدن گزارش یک یوزر: python quick_report.py <شماره>[/cyan]")
    console.print(f"[cyan]مثال: python quick_report.py 1[/cyan]\n")


def display_user_report(report):
    """نمایش گزارش یک یوزر"""
    console.print("\n" + "="*80)
    console.print(f"[bold cyan]گزارش جزئی {report['username']}[/bold cyan]")
    console.print(f"امتیاز کلی کیفیت: {report['overall_quality_score']:.1f}%")
    console.print(f"تعداد تسک‌های دارای مشکل: {report['issues_with_problems']} از {report['total_issues']}")
    console.print("="*80)
    
    if not report['quality_issues']:
        console.print("\n[green]✓ همه تسک‌ها کامل و بدون مشکل هستند![/green]")
        return
    
    # جدول تسک‌ها
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("کلید تسک", style="cyan", no_wrap=True)
    table.add_column("عنوان", style="white", max_width=40)
    table.add_column("امتیاز", justify="center", style="yellow")
    table.add_column("مشکلات", style="red", max_width=50)
    
    for issue in report['quality_issues']:
        issues_text = "\n".join(f"• {i}" for i in issue['issues_found'])
        
        table.add_row(
            issue['issue_key'],
            issue['issue_summary'],
            f"{issue['quality_score']:.0f}%",
            issues_text
        )
    
    console.print("\n")
    console.print(table)
    console.print("\n")


def main():
    """اجرای اصلی"""
    
    # پیدا کردن آخرین فایل
    json_file = find_latest_json()
    
    if not json_file:
        console.print("\n[red]❌ هیچ گزارشی یافت نشد![/red]")
        console.print("\n[yellow]ابتدا یکی از این دستورات را اجرا کنید:[/yellow]")
        console.print("  python get_real_users.py")
        console.print("  python demo_output.py")
        return
    
    # بارگذاری داده‌ها
    reports = load_reports(json_file)
    
    if not reports:
        console.print("[red]فایل خالی است![/red]")
        return
    
    # اگر شماره یوزر داده شده
    if len(sys.argv) > 1:
        try:
            user_num = int(sys.argv[1])
            if 1 <= user_num <= len(reports):
                display_user_report(reports[user_num - 1])
            else:
                console.print(f"[red]شماره باید بین 1 تا {len(reports)} باشد![/red]")
        except ValueError:
            console.print("[red]لطفاً یک عدد معتبر وارد کنید![/red]")
    else:
        # نمایش لیست
        console.print(f"\n[green]✓ تعداد {len(reports)} یوزر یافت شد[/green]\n")
        display_users_list(reports)


if __name__ == "__main__":
    main()

