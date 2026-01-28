#!/usr/bin/env python3
"""
نمایش آخرین نتایج - بدون نیاز به اتصال جیرا
"""

import json
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.prompt import IntPrompt, Prompt
from rich.panel import Panel

console = Console()


def find_latest_json():
    """پیدا کردن آخرین فایل JSON"""
    reports_dir = Path('reports')
    if not reports_dir.exists():
        return None
    
    json_files = list(reports_dir.glob('quality_reports_*.json'))
    if not json_files:
        return None
    
    # آخرین فایل
    latest = max(json_files, key=lambda p: p.stat().st_mtime)
    return latest


def load_reports(json_file):
    """بارگذاری گزارش‌ها از JSON"""
    with open(json_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def display_users_table(reports):
    """نمایش جدول یوزرها"""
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


def display_user_details(report):
    """نمایش جزئیات یک یوزر"""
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


def save_user_report_txt(report, output_dir='reports'):
    """ذخیره گزارش متنی یک یوزر"""
    from datetime import datetime
    
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    # نام فایل امن
    safe_username = "".join(c if c.isalnum() or c in ('-', '_') else '_' for c in report['username'])
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"quality_report_{safe_username}_{timestamp}.txt"
    filepath = output_path / filename
    
    # تولید محتوا
    lines = []
    lines.append("="*80)
    lines.append(f"گزارش کیفیت تسک‌های جیرا - {report['username']}")
    lines.append(f"تاریخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("="*80)
    lines.append("")
    lines.append(f"امتیاز کلی کیفیت: {report['overall_quality_score']:.1f}%")
    lines.append(f"تعداد کل تسک‌ها: {report['total_issues']}")
    lines.append(f"تسک‌های دارای مشکل: {report['issues_with_problems']}")
    lines.append("")
    
    if not report['quality_issues']:
        lines.append("✓ همه تسک‌ها کامل و بدون مشکل هستند!")
    else:
        lines.append("تسک‌های نیازمند بهبود:")
        lines.append("-"*80)
        
        for i, issue in enumerate(report['quality_issues'], 1):
            lines.append(f"\n{i}. {issue['issue_key']}: {issue['issue_summary']}")
            lines.append(f"   امتیاز کیفیت: {issue['quality_score']:.0f}%")
            lines.append(f"   وضعیت: {issue['status']}")
            
            if issue['issues_found']:
                lines.append("   مشکلات:")
                for problem in issue['issues_found']:
                    lines.append(f"     • {problem}")
            
            if issue['missing_fields']:
                lines.append(f"   فیلدهای گمشده: {', '.join(issue['missing_fields'])}")
    
    lines.append("")
    lines.append("="*80)
    lines.append("توصیه‌ها:")
    lines.append("1. برای هر تسک، توضیحات کامل و واضحی بنویسید")
    lines.append("2. تعریف انجام شده (DoD) را برای هر تسک مشخص کنید")
    lines.append("3. بازبین (Reviewer) را برای تسک‌ها تعیین کنید")
    lines.append("4. معیارهای پذیرش (Acceptance Criteria) را مشخص کنید")
    lines.append("="*80)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))
    
    return filepath


def main():
    """اجرای اصلی"""
    
    console.print(Panel.fit(
        "[bold blue]نمایش آخرین نتایج[/bold blue]\n"
        "بدون نیاز به اتصال جیرا",
        border_style="blue"
    ))
    
    # پیدا کردن آخرین فایل
    console.print("\n[blue]در حال جستجوی آخرین گزارش...[/blue]")
    json_file = find_latest_json()
    
    if not json_file:
        console.print("\n[red]❌ هیچ گزارشی یافت نشد![/red]")
        console.print("\n[yellow]ابتدا یکی از این دستورات را اجرا کنید:[/yellow]")
        console.print("  python get_real_users.py")
        console.print("  python demo_output.py")
        return
    
    console.print(f"[green]✓ فایل یافت شد: {json_file.name}[/green]")
    
    # بارگذاری داده‌ها
    reports = load_reports(json_file)
    
    if not reports:
        console.print("[red]فایل خالی است![/red]")
        return
    
    console.print(f"[green]✓ تعداد {len(reports)} یوزر یافت شد[/green]\n")
    
    # نمایش جدول
    display_users_table(reports)
    
    # انتخاب یوزر
    while True:
        console.print("\n[bold]انتخاب کنید:[/bold]")
        
        try:
            choice = IntPrompt.ask(
                f"شماره یوزر (1-{len(reports)}) یا 0 برای خروج",
                default=0
            )
            
            if choice == 0:
                console.print("\n[green]خروج...[/green]")
                break
            
            if 1 <= choice <= len(reports):
                selected_report = reports[choice - 1]
                
                # نمایش جزئیات
                display_user_details(selected_report)
                
                # ذخیره؟
                save = Prompt.ask(
                    "\nآیا می‌خواهید این گزارش را ذخیره کنید؟",
                    choices=["y", "n"],
                    default="y"
                )
                
                if save.lower() == 'y':
                    filepath = save_user_report_txt(selected_report)
                    console.print(f"\n[green]✓ گزارش ذخیره شد: {filepath}[/green]")
                
                # ادامه؟
                another = Prompt.ask(
                    "\nیوزر دیگری را ببینیم؟",
                    choices=["y", "n"],
                    default="y"
                )
                
                if another.lower() != 'y':
                    break
            else:
                console.print(f"[red]لطفاً عددی بین 1 تا {len(reports)} وارد کنید![/red]")
                
        except KeyboardInterrupt:
            console.print("\n[yellow]متوقف شد[/yellow]")
            break
        except Exception as e:
            console.print(f"[red]خطا: {e}[/red]")


if __name__ == "__main__":
    main()

