#!/usr/bin/env python3
"""
Setup script for Jira Issue Quality Checker
اسکریپت راه‌اندازی ابزار بررسی کیفیت تسک‌های جیرا
"""

import os
from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.panel import Panel

console = Console()


def main():
    """راه‌اندازی ابزار بررسی کیفیت تسک‌های جیرا."""
    
    console.print(Panel.fit(
        "[bold blue]راه‌اندازی ابزار بررسی کیفیت تسک‌های جیرا[/bold blue]\n"
        "Jira Issue Quality Checker Setup",
        border_style="blue"
    ))
    
    # بررسی فایل .env
    env_file = Path('.env')
    
    if env_file.exists():
        console.print("[green]✓ فایل .env موجود است[/green]")
        
        # خواندن محتوای فعلی
        with open(env_file, 'r', encoding='utf-8') as f:
            env_content = f.read()
        
        # بررسی تنظیمات مورد نیاز
        has_jira_url = 'JIRA_URL=' in env_content
        has_jira_token = 'JIRA_PERSONAL_ACCESS_TOKEN=' in env_content
        
        if has_jira_url and has_jira_token:
            console.print("[green]✓ تنظیمات جیرا موجود است[/green]")
            
            # نمایش تنظیمات فعلی
            for line in env_content.split('\n'):
                if line.startswith('JIRA_URL='):
                    console.print(f"[cyan]  {line}[/cyan]")
                elif line.startswith('JIRA_PERSONAL_ACCESS_TOKEN='):
                    token = line.split('=', 1)[1]
                    masked_token = token[:10] + '...' if len(token) > 10 else '***'
                    console.print(f"[cyan]  JIRA_PERSONAL_ACCESS_TOKEN={masked_token}[/cyan]")
            
            update = Confirm.ask("\nآیا می‌خواهید تنظیمات را به‌روزرسانی کنید؟", default=False)
            
            if not update:
                console.print("\n[green]راه‌اندازی کامل شد! می‌توانید ابزار را اجرا کنید:[/green]")
                console.print("[yellow]python check_issues.py[/yellow]")
                return
        else:
            console.print("[yellow]⚠ تنظیمات جیرا ناقص است[/yellow]")
    else:
        console.print("[yellow]⚠ فایل .env وجود ندارد[/yellow]")
        
        # کپی از فایل نمونه
        example_file = Path('.env.issue_checker')
        if example_file.exists():
            create = Confirm.ask("آیا می‌خواهید فایل .env ایجاد شود؟", default=True)
            if create:
                import shutil
                shutil.copy(example_file, env_file)
                console.print("[green]✓ فایل .env ایجاد شد[/green]")
    
    # دریافت اطلاعات از کاربر
    console.print("\n[bold]لطفاً اطلاعات جیرا را وارد کنید:[/bold]")
    
    jira_url = Prompt.ask(
        "آدرس جیرا (JIRA_URL)",
        default="https://jira.bz91.ir"
    )
    
    jira_token = Prompt.ask(
        "توکن دسترسی جیرا (JIRA_PERSONAL_ACCESS_TOKEN)",
        default="MTUxMjg2MTI5MjQxOktHWMSDAZehPNrB9J19k6DN/SIH"
    )
    
    # فیلترهای اختیاری
    console.print("\n[bold]فیلترهای اختیاری:[/bold]")
    
    add_filters = Confirm.ask("آیا می‌خواهید فیلترهای اختیاری اضافه کنید؟", default=False)
    
    project_keys = ""
    start_date = ""
    end_date = ""
    
    if add_filters:
        project_keys = Prompt.ask(
            "کلیدهای پروژه (جدا شده با کاما، مثال: PROJ1,PROJ2)",
            default=""
        )
        
        start_date = Prompt.ask(
            "تاریخ شروع (YYYY-MM-DD)",
            default=""
        )
        
        end_date = Prompt.ask(
            "تاریخ پایان (YYYY-MM-DD)",
            default=""
        )
    
    # ساخت محتوای فایل .env
    env_content = f"""# Jira Issue Quality Checker - تنظیمات محیطی

# تنظیمات جیرا
JIRA_URL={jira_url}
JIRA_PERSONAL_ACCESS_TOKEN={jira_token}

# تنظیمات OpenAI (اختیاری - فقط برای تحلیل worklog ها نیاز است)
# OPENAI_API_KEY=your-openai-api-key

# فیلترهای اختیاری
"""
    
    if project_keys:
        env_content += f"PROJECT_KEYS={project_keys}\n"
    else:
        env_content += "# PROJECT_KEYS=PROJ1,PROJ2,PROJ3\n"
    
    if start_date:
        env_content += f"START_DATE={start_date}\n"
    else:
        env_content += "# START_DATE=2024-01-01\n"
    
    if end_date:
        env_content += f"END_DATE={end_date}\n"
    else:
        env_content += "# END_DATE=2024-12-31\n"
    
    env_content += """
# تنظیمات اختیاری
# MAX_RESULTS_PER_PAGE=100
# REQUEST_TIMEOUT=30
"""
    
    # ذخیره فایل
    try:
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(env_content)
        
        console.print("\n[green]✓ فایل .env با موفقیت ذخیره شد![/green]")
        
        # تست اتصال
        test_connection = Confirm.ask("\nآیا می‌خواهید اتصال به جیرا را تست کنید؟", default=True)
        
        if test_connection:
            console.print("\n[blue]در حال تست اتصال به جیرا...[/blue]")
            import subprocess
            result = subprocess.run(['python', 'test_auth.py'], capture_output=True, text=True)
            
            if result.returncode == 0:
                console.print("[green]✓ اتصال به جیرا موفقیت‌آمیز بود![/green]")
            else:
                console.print("[red]✗ خطا در اتصال به جیرا[/red]")
                console.print(result.stderr)
        
        # راهنمای استفاده
        console.print("\n" + "="*60)
        console.print("[bold green]راه‌اندازی کامل شد![/bold green]")
        console.print("\n[bold]دستورات مفید:[/bold]")
        console.print("  [yellow]python check_issues.py[/yellow]")
        console.print("    بررسی همه تسک‌ها")
        console.print()
        console.print("  [yellow]python check_issues.py --export-csv --save-reports[/yellow]")
        console.print("    بررسی و ذخیره گزارش‌ها")
        console.print()
        console.print("  [yellow]python check_issues.py -v[/yellow]")
        console.print("    بررسی با جزئیات کامل")
        console.print()
        console.print("  [yellow]python check_issues.py --help[/yellow]")
        console.print("    نمایش راهنمای کامل")
        console.print()
        console.print("[cyan]برای اطلاعات بیشتر، فایل ISSUE_QUALITY_CHECKER_README.md را مطالعه کنید[/cyan]")
        console.print("="*60)
        
    except Exception as e:
        console.print(f"\n[red]خطا در ذخیره فایل .env: {e}[/red]")


if __name__ == "__main__":
    main()

