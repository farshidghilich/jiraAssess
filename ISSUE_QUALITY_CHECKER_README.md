# ابزار بررسی کیفیت تسک‌های جیرا

# Jira Issue Quality Checker

این ابزار برای بررسی کیفیت تسک‌های جیرا و شناسایی مشکلات رایج طراحی شده است.

## مشکلاتی که این ابزار شناسایی می‌کند:

1. **نداشتن Description (توضیحات)**

   - تسک‌هایی که توضیحات ندارند یا توضیحات بسیار کوتاهی دارند

2. **نداشتن DoD (Definition of Done)**

   - تعریف انجام شده مشخص نشده است

3. **نداشتن Reviewer (بازبین)**

   - بازبین برای تسک تعیین نشده است

4. **نداشتن Acceptance Criteria (معیارهای پذیرش)**
   - معیارهای پذیرش مشخص نشده است

## نصب و راه‌اندازی

### 1. نصب وابستگی‌ها

```bash
pip install -r requirements.txt
```

### 2. تنظیم فایل محیطی

فایل `.env.issue_checker` را کپی کرده و به `.env` تغییر نام دهید:

```bash
cp .env.issue_checker .env
```

یا اگر قبلاً فایل `.env` دارید، محتویات زیر را به آن اضافه کنید:

```env
JIRA_URL=https://jira.bz91.ir
JIRA_PERSONAL_ACCESS_TOKEN=MTUxMjg2MTI5MjQxOktHWMSDAZehPNrB9J19k6DN/SIH
```

**نکته:** برای این ابزار نیازی به `OPENAI_API_KEY` نیست (فقط برای تحلیل worklog ها لازم است).

### 3. تست اتصال

```bash
python test_auth.py
```

## استفاده

### بررسی همه تسک‌ها

```bash
python check_issues.py
```

### بررسی تسک‌های خاص

```bash
python check_issues.py --issues PROJ-123,PROJ-456,PROJ-789
```

### خروجی CSV

```bash
python check_issues.py --export-csv
```

### خروجی JSON

```bash
python check_issues.py --export-json
```

### ذخیره گزارش‌های متنی برای هر کاربر

```bash
python check_issues.py --save-reports
```

### نمایش جزئیات بیشتر

```bash
python check_issues.py -v
```

### ترکیب گزینه‌ها

```bash
python check_issues.py --export-csv --export-json --save-reports -v
```

### فیلتر بر اساس امتیاز کیفیت

فقط تسک‌هایی که امتیاز کیفیت کمتر از 80 دارند را نمایش بده:

```bash
python check_issues.py --min-quality 80
```

### ارسال ایمیل به کاربران

```bash
python check_issues.py --send-email \
  --sender-email your-email@company.com \
  --sender-password your-password \
  --smtp-server smtp.gmail.com \
  --smtp-port 587
```

**نکته:** برای ارسال ایمیل، باید ایمیل کاربران در جیرا ثبت شده باشد.

## فیلتر کردن تسک‌ها

می‌توانید در فایل `.env` فیلترهای زیر را تنظیم کنید:

### فیلتر بر اساس پروژه

```env
PROJECT_KEYS=PROJ1,PROJ2,PROJ3
```

### فیلتر بر اساس تاریخ

```env
START_DATE=2024-01-01
END_DATE=2024-12-31
```

## خروجی‌ها

### 1. نمایش در کنسول

ابزار یک جدول خلاصه نمایش می‌دهد که شامل:

- نام کاربر
- تعداد کل تسک‌ها
- تعداد تسک‌های دارای مشکل
- امتیاز کیفیت (0-100%)
- وضعیت (عالی/متوسط/ضعیف)

### 2. گزارش CSV

فایل CSV شامل جزئیات کامل تمام تسک‌های دارای مشکل:

- کاربر
- کلید تسک
- عنوان تسک
- وضعیت
- اولویت
- امتیاز کیفیت
- فیلدهای گمشده
- مشکلات

مسیر: `reports/quality_reports_YYYYMMDD_HHMMSS.csv`

### 3. گزارش JSON

فایل JSON شامل تمام اطلاعات به صورت ساختاریافته.

مسیر: `reports/quality_reports_YYYYMMDD_HHMMSS.json`

### 4. گزارش‌های متنی

برای هر کاربری که تسک دارای مشکل دارد، یک فایل متنی جداگانه ایجاد می‌شود.

مسیر: `reports/quality_report_USERNAME_YYYYMMDD_HHMMSS.txt`

### 5. ایمیل

گزارش به صورت HTML و متن ساده به ایمیل کاربران ارسال می‌شود.

## امتیازدهی کیفیت

هر تسک بر اساس معیارهای زیر امتیازدهی می‌شود:

- **100 امتیاز:** تسک کامل و بدون مشکل
- **-40 امتیاز:** نداشتن Description
- **-30 امتیاز:** نداشتن DoD
- **-20 امتیاز:** نداشتن Reviewer
- **-10 امتیاز:** نداشتن Acceptance Criteria

### رنگ‌بندی وضعیت:

- 🟢 **عالی (90-100%):** تسک کامل یا با مشکلات جزئی
- 🟡 **متوسط (70-89%):** نیاز به بهبود دارد
- 🔴 **ضعیف (0-69%):** نیاز به بهبود فوری

## مثال‌های کاربردی

### سناریو 1: بررسی روزانه

```bash
# بررسی تسک‌های امروز و ذخیره گزارش
python check_issues.py --export-csv --save-reports
```

### سناریو 2: بررسی پروژه خاص

ابتدا در `.env` تنظیم کنید:

```env
PROJECT_KEYS=MYPROJECT
```

سپس اجرا کنید:

```bash
python check_issues.py -v
```

### سناریو 3: ارسال گزارش هفتگی

```bash
# بررسی تسک‌های هفته گذشته و ارسال ایمیل
python check_issues.py \
  --send-email \
  --sender-email team-lead@company.com \
  --sender-password ******** \
  --export-csv
```

### سناریو 4: بررسی تسک‌های با کیفیت پایین

```bash
# فقط تسک‌هایی که امتیاز کمتر از 70 دارند
python check_issues.py --min-quality 70 --save-reports -v
```

## عیب‌یابی

### خطا: "Missing required environment variables"

مطمئن شوید که فایل `.env` وجود دارد و شامل:

```env
JIRA_URL=https://jira.bz91.ir
JIRA_PERSONAL_ACCESS_TOKEN=your-token
```

### خطا: "Authentication failed"

1. توکن جیرا را بررسی کنید
2. مطمئن شوید که توکن منقضی نشده است
3. دسترسی‌های توکن را بررسی کنید

### خطا: "No issues found"

1. فیلترهای `PROJECT_KEYS` و `START_DATE/END_DATE` را بررسی کنید
2. مطمئن شوید که تسک‌هایی در جیرا وجود دارد
3. دسترسی‌های کاربری را بررسی کنید

## فیلدهای سفارشی جیرا

اگر جیرای شما از فیلدهای سفارشی برای DoD یا Reviewer استفاده می‌کند، می‌توانید در فایل `issue_quality_checker.py` آن‌ها را تنظیم کنید:

```python
self.dod_field_names = [
    'customfield_10100',  # شناسه فیلد سفارشی DoD شما
    'customfield_10101',
    'dod',
    'definition of done',
]

self.reviewer_field_names = [
    'customfield_10200',  # شناسه فیلد سفارشی Reviewer شما
    'customfield_10201',
    'reviewer',
    'reviewers',
]
```

## توسعه و سفارشی‌سازی

### افزودن معیار بررسی جدید

در فایل `issue_quality_checker.py` متد جدیدی اضافه کنید:

```python
def check_your_custom_field(self, issue_data: Dict[str, Any]) -> bool:
    """بررسی فیلد سفارشی شما."""
    fields = issue_data.get('fields', {})
    # منطق بررسی شما
    return True  # یا False
```

سپس در متد `check_issue_quality` از آن استفاده کنید.

### تغییر امتیازدهی

در متد `check_issue_quality` وزن‌های امتیازدهی را تغییر دهید:

```python
if not has_description:
    quality_score -= 40  # تغییر این عدد
```

## پشتیبانی

برای گزارش مشکلات یا پیشنهادات، لطفاً با تیم توسعه تماس بگیرید.

## مجوز

این ابزار برای استفاده داخلی تیم طراحی شده است.
