#!/usr/bin/env python3
"""
Demo - نمایش خروجی نمونه ابزار
"""

from datetime import datetime
from models import IssueQualityCheck, UserIssueReport
from report_sender import ReportSender

# ایجاد داده‌های نمونه
demo_issues = [
    IssueQualityCheck(
        issue_key="PLT-101",
        issue_summary="پیاده‌سازی سیستم لاگین",
        assignee="علی احمدی",
        reporter="مدیر پروژه",
        status="In Progress",
        priority="High",
        has_description=False,
        has_dod=False,
        has_reviewer=True,
        has_acceptance_criteria=False,
        missing_fields=["Description", "Definition of Done", "Acceptance Criteria"],
        quality_score=30.0,
        issues_found=[
            "توضیحات (Description) وجود ندارد یا بسیار کوتاه است",
            "تعریف انجام شده (DoD) مشخص نشده است",
            "معیارهای پذیرش (Acceptance Criteria) مشخص نشده است"
        ],
        created=datetime.now(),
        updated=datetime.now()
    ),
    IssueQualityCheck(
        issue_key="PLT-102",
        issue_summary="طراحی رابط کاربری داشبورد",
        assignee="علی احمدی",
        reporter="مدیر پروژه",
        status="To Do",
        priority="Medium",
        has_description=True,
        has_dod=False,
        has_reviewer=False,
        has_acceptance_criteria=True,
        missing_fields=["Definition of Done", "Reviewer"],
        quality_score=50.0,
        issues_found=[
            "تعریف انجام شده (DoD) مشخص نشده است",
            "بازبین (Reviewer) تعیین نشده است"
        ],
        created=datetime.now(),
        updated=datetime.now()
    ),
    IssueQualityCheck(
        issue_key="PLT-103",
        issue_summary="بهینه‌سازی کوئری‌های دیتابیس",
        assignee="سارا محمدی",
        reporter="تیم لید",
        status="In Progress",
        priority="High",
        has_description=True,
        has_dod=True,
        has_reviewer=True,
        has_acceptance_criteria=False,
        missing_fields=["Acceptance Criteria"],
        quality_score=90.0,
        issues_found=[
            "معیارهای پذیرش (Acceptance Criteria) مشخص نشده است"
        ],
        created=datetime.now(),
        updated=datetime.now()
    ),
    IssueQualityCheck(
        issue_key="PLT-104",
        issue_summary="رفع باگ صفحه پروفایل",
        assignee="سارا محمدی",
        reporter="QA تیم",
        status="Done",
        priority="Low",
        has_description=True,
        has_dod=True,
        has_reviewer=True,
        has_acceptance_criteria=True,
        missing_fields=[],
        quality_score=100.0,
        issues_found=[],
        created=datetime.now(),
        updated=datetime.now()
    ),
    IssueQualityCheck(
        issue_key="PLT-105",
        issue_summary="پیاده‌سازی API جدید",
        assignee="حسین رضایی",
        reporter="مدیر فنی",
        status="In Review",
        priority="High",
        has_description=False,
        has_dod=True,
        has_reviewer=True,
        has_acceptance_criteria=False,
        missing_fields=["Description", "Acceptance Criteria"],
        quality_score=50.0,
        issues_found=[
            "توضیحات (Description) وجود ندارد یا بسیار کوتاه است",
            "معیارهای پذیرش (Acceptance Criteria) مشخص نشده است"
        ],
        created=datetime.now(),
        updated=datetime.now()
    ),
    IssueQualityCheck(
        issue_key="PLT-106",
        issue_summary="تست واحد برای ماژول پرداخت",
        assignee="Unassigned",
        reporter="تیم لید",
        status="To Do",
        priority="Medium",
        has_description=False,
        has_dod=False,
        has_reviewer=False,
        has_acceptance_criteria=False,
        missing_fields=["Description", "Definition of Done", "Reviewer", "Acceptance Criteria"],
        quality_score=0.0,
        issues_found=[
            "توضیحات (Description) وجود ندارد یا بسیار کوتاه است",
            "تعریف انجام شده (DoD) مشخص نشده است",
            "بازبین (Reviewer) تعیین نشده است",
            "معیارهای پذیرش (Acceptance Criteria) مشخص نشده است"
        ],
        created=datetime.now(),
        updated=datetime.now()
    ),
]

# گروه‌بندی بر اساس کاربر
users = {}
for issue in demo_issues:
    if issue.assignee not in users:
        users[issue.assignee] = []
    users[issue.assignee].append(issue)

# ایجاد گزارش برای هر کاربر
user_reports = []
for username, issues in users.items():
    issues_with_problems = [i for i in issues if i.quality_score < 100]
    overall_score = sum(i.quality_score for i in issues) / len(issues)
    
    report = UserIssueReport(
        username=username,
        email=f"{username.replace(' ', '.').lower()}@company.com" if username != "Unassigned" else None,
        total_issues=len(issues),
        issues_with_problems=len(issues_with_problems),
        quality_issues=issues_with_problems,
        overall_quality_score=overall_score
    )
    user_reports.append(report)

# نمایش و ذخیره گزارش‌ها
sender = ReportSender()

print("="*80)
print("نمونه خروجی ابزار بررسی کیفیت تسک‌های جیرا")
print("="*80)

# 1. نمایش خلاصه در کنسول
sender.display_summary(user_reports)

# 2. نمایش جزئیات هر کاربر
print("\n" + "="*80)
print("گزارش جزئی هر کاربر:")
print("="*80)

for report in user_reports:
    if report.issues_with_problems > 0:
        sender.display_user_report(report)

# 3. ذخیره فایل CSV کامل
csv_file = sender.export_to_csv(user_reports)
print(f"\n✓ فایل CSV کامل ذخیره شد: {csv_file}")

# 4. ذخیره گزارش متنی برای هر کاربر
print("\n✓ گزارش‌های متنی برای هر کاربر:")
saved_files = sender.save_all_reports(user_reports)

# 5. ذخیره JSON
json_file = sender.export_to_json(user_reports)
print(f"\n✓ فایل JSON ذخیره شد: {json_file}")

print("\n" + "="*80)
print("✓ تمام گزارش‌ها در پوشه 'reports/' ذخیره شدند")
print("="*80)

print("\n📁 فایل‌های ایجاد شده:")
print(f"  1. {csv_file} - فایل CSV با تمام تسک‌ها و ایرادات")
print(f"  2. {json_file} - فایل JSON کامل")
for f in saved_files:
    print(f"  3. {f} - گزارش متنی")

print("\n💡 نکته: این یک نمونه دمو است. وقتی به جیرا متصل شوید،")
print("   ابزار دقیقاً همین خروجی‌ها را با داده‌های واقعی شما تولید می‌کند.")

