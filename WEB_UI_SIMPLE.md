# Jira Quality Checker - Web Interface

## Quick Start

1. **Run the Web App:**

   ```bash
   python web_app.py
   ```

   Or double-click: `run_web_app.bat`

2. **Open Browser:**
   Go to: http://localhost:5000

3. **Use the Interface:**
   - Select Project, Sprint, User (optional)
   - Set limit for number of issues
   - Click "Check Quality"
   - View results and download reports

## Features

✅ **Clean & Simple Design**

- Light theme only (no dark mode confusion)
- Easy to read tables and cards
- Responsive design for all devices

✅ **Quality Analysis**

- Check DoD, Reviewers, Descriptions
- Quality scores for each issue
- Problem identification

✅ **Time Tracking**

- View worklogs for each issue
- Total time spent per user
- Time spent per issue

✅ **Export Options**

- Download CSV reports
- Download JSON data
- Complete user reports

## Interface Overview

- **Left Panel:** Filters (Project, Sprint, User, Limit)
- **Right Panel:** Results with user cards and issue tables
- **Stats Card:** Quick overview of totals and quality scores
- **Issue Details:** Click eye icon to view detailed information

## Requirements

- Python 3.7+
- Flask
- Valid Jira connection (configured in config.py)

The interface is now clean, simple, and easy to use for your team!
