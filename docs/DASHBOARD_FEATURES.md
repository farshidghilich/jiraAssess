# Jira Quality Checker Dashboard - Complete Feature Set

## 🎯 Project Goal

**Reduce team's Jira access** by providing comprehensive insights and status information directly from the dashboard.

---

## 📊 Dashboard Overview

### Main Interface Components

#### 1. **Filter Section** (Top of page)

- **Project Selector**: Choose which Jira project to analyze
- **Sprint Selector**: Filter by specific sprint or view all sprints
- **User Selector**: View specific user's data or all team members
- **Date Range**:
  - Start Date input
  - End Date input
  - Filters all worklogs and backlog completion by date
- **Review Tasks Toggle**: "Show only my review tasks" checkbox
  - When enabled: Shows only issues where the selected user is a reviewer
  - Toggles `review_mode=true` in API
- **Generate Button**: Fetch and render dashboard data

---

## 📈 Dashboard Sections

### 1. **Overall Statistics Cards** (First row)

Display 4 key metrics aggregated across all selected data:

- **Total Tasks**: Sum of all issues for the team
- **Quality Score**: Average quality percentage across all issues
- **Completion Rate**: Percentage of tasks in "Done" status
- **Review Tasks**: Count of issues where current user is reviewer

### 2. **Top Quality Issues Summary** (Card section)

Shows the **top 5 most common quality issues** across the entire team:

- Aggregates all quality problems from all issues
- Ranks by frequency of occurrence
- Shows count and percentage for each issue type
- Helps identify systemic quality problems

### 3. **Team Performance Grid**

Per-user performance visualization:

- **Quality Score**: Progress bar showing team member's average quality %
- **Completion Rate**: Progress bar showing % of tasks completed
- **Task Count**: Number of tasks assigned
- **Time Spent**: Total time logged (formatted as hours/minutes)
- Color-coded bars for easy visual comparison

---

## 📋 Detailed Tabs

### Tab 1: **Tasks**

Detailed task table for each team member:

- **Issue Key** (Clickable): Click to open task details in a modal
- Status (Done, In Progress, etc.)
- Quality Score (with color badges)
- Time Spent
- Number of Problems found

### Tab 2: **Daily Summary**

Worklog activity grouped by date:

- Date
- Tasks worked on that day
- Contributors/authors who worked
- Number of worklogs
- Total time spent
- Helps see daily productivity trends

### Tab 3: **Worklogs**

Complete time tracking history:

- **Issue Key**
- Author/Assignee
- Date logged
- Time spent (formatted)
- **Work comment/description** (Click row to see full comment in modal)
- Filtered by selected date range

### Tab 4: **Quality Issues**

Detailed quality problems by user:

- Shows only issues with problems
- Lists each problem type
- Grouped by team member
- Helps identify who needs support

---

## 🔍 Interactive Features

### Task Details Modal

Click on any **Issue Key** in the Tasks tab to open a detailed modal showing:

- Task status and assignee
- Quality score with color coding
- Detailed list of quality issues found
- All reviewers assigned
- Complete worklog history with dates and comments
- Description, DoD, and Acceptance Criteria status
- **"Open in Jira"** button to view the task directly in Jira

### Worklog Details Modal

Click on any **worklog row** in the Worklogs tab to see:

- Full issue key and author
- Complete date and time information
- Exact time spent on the task
- Full comment/work description without truncation

---

## 🔄 Filtering & Date Range

All data respects the selected filters:

### Date Range Behavior

- **Start Date**: Only shows issues/worklogs from this date onward
- **End Date**: Only shows issues/worklogs up to this date
- **Backlog Completion**: Counts issues completed within the date range
- **Worklogs**: Filters logs by the started date

### Review Mode

When "Show only my review tasks" is enabled:

- Shows only issues where selected user is in the Reviewer field
- Useful for tracking tasks requiring approval
- Works with date range filters

---

## 📊 API Endpoints Used

### `/api/config`

Returns Jira configuration including the Jira URL for linking

### `/api/projects`

Returns available Jira projects for selection

### `/api/sprints/<project_key>`

Returns sprints for selected project

### `/api/users/<project_key>`

Returns team members in project

### `/api/check-quality`

Main dashboard data endpoint - accepts:

- `project`: Project key
- `sprint`: Sprint ID (optional)
- `username`: Team member name (optional)
- `start_date`: YYYY-MM-DD format
- `end_date`: YYYY-MM-DD format
- `review_mode`: "true" to show only review tasks
- `limit`: Number of issues to fetch (default: 500)

**Response includes:**

- Metadata: Overall stats
- Reports: Per-user data with:
  - Total issues
  - Quality score
  - Backlog completion percentage
  - All issues (with status, quality, problems, worklogs)
  - All logs (with author, time, dates, comments)

---

## 🎨 UI Features

### Design Principles

- **Overview First**: Dashboard shows summary stats immediately
- **Drill-Down**: Click tabs to see detailed information
- **Progressive Disclosure**: Hide complexity until needed
- **Interactive Elements**: Click tasks and logs for details
- **RTL Support**: Full right-to-left layout for Persian users
- **Responsive**: Works on desktop, tablet, mobile

### Visual Indicators

- **Quality Badges**:
  - 🟢 Green: 90%+ quality
  - 🟡 Yellow: 70-89% quality
  - 🔴 Red: <70% quality
- **Progress Bars**: Color-coded by performance level
- **Status Badges**: Easy identification of task status
- **Clickable Elements**: Tasks and logs are clickable for details

### Dark/Light Theme

- Bootstrap 5 responsive design
- Uses native Bootstrap color scheme
- Font Awesome icons for clarity

---

## 🚀 Recent Enhancements

### Task Details Modal (NEW)

- Click any issue key to view full details
- Shows status, quality, and all quality issues
- Lists all assigned reviewers
- Shows complete worklog history
- Direct link to open task in Jira

### Worklog Details Modal (NEW)

- Click any worklog row to see full details
- Shows complete comment without truncation
- Display full date and time information
- Useful for reviewing detailed work descriptions

### Daily Summary Tab

- Groups worklogs by date for daily view
- Shows contributors and task counts per day
- Helpful for tracking team velocity
- Automatically rendered when dashboard loads

### Review Tasks Support

- Fixed checkbox functionality
- Properly sends `review_mode=true` to API
- Works with other filters
- Shows reviewer count in main stats

### Date Range Filtering

- Both start and end dates fully functional
- Filters worklogs and backlog completion
- Percentage calculations respect date range
- No data outside range is shown

### Backlog Completion Percentage

- Calculates % of tasks completed in date range
- Shows absolute count of completed items
- Displayed in stats and per-user reports
- Based on issue updated date

---

## 💡 Use Cases

### 1. **Weekly Team Check-in**

```
- Select Current Sprint
- Set date range to current week
- View Team Performance grid
- Drill into Tasks tab for details
- Check Daily Summary for velocity trends
```

### 2. **Quality Audit**

```
- Leave User/Sprint unselected (see all)
- Click Generate
- Review "Top Quality Issues" summary
- Drill into Quality Issues tab
- Identify patterns and training needs
```

### 3. **Individual Performance Review**

```
- Select specific User
- Set date range (e.g., last month)
- Review stats card and quality score
- Check worklogs for time tracking
- Click task names to see full details
- Identify quality improvement areas
```

### 4. **Review Task Tracking**

```
- Select User
- Check "Show only my review tasks"
- Set date range
- See only issues assigned for review
- Click to see task details and quality issues
```

### 5. **Detailed Worklog Review**

```
- Go to Worklogs tab
- Set date range to specific period
- Click any worklog row to see full comment
- Review work descriptions and time tracking
```

---

## 🔧 Technical Stack

### Frontend

- **Framework**: Vanilla JavaScript (class-based)
- **UI Library**: Bootstrap 5.1.3
- **Icons**: Font Awesome 6
- **HTTP**: Fetch API
- **Storage**: Session data only
- **Modals**: Bootstrap Modal API

### Backend

- **Framework**: Flask 3.1.2
- **Language**: Python 3.13
- **Async**: asyncio for parallel API calls
- **Validation**: Pydantic v2
- **API Integration**: Jira via requests library

### Key Files

- `templates/dashboard.html`: Main UI template with modals
- `static/dashboard.js`: Dashboard logic (650+ lines) with modal methods
- `web_app.py`: Flask API endpoints
- `issue_quality_checker.py`: Quality analysis logic
- `models.py`: Data models with Pydantic

---

## 📝 Data Model

### IssueQualityCheck

```python
{
  "issue_key": str,
  "assignee": str,
  "status": str,
  "quality_score": float,  # 0-100
  "has_description": bool,
  "has_dod": bool,
  "has_acceptance_criteria": bool,
  "has_reviewer": bool,
  "reviewers": List[str],  # List of reviewer names
  "issues_found": List[str],
  "worklogs": List[...],
  "total_time_spent_formatted": str
}
```

### UserIssueReport

```python
{
  "username": str,
  "total_issues": int,
  "overall_quality_score": float,
  "backlog_completion_percentage": float,  # % completed in date range
  "backlog_completed": List[str],  # List of completed issue keys
  "all_issues": List[IssueQualityCheck],
  "all_logs": List[...]  # All worklogs in date range
}
```

---

## ✅ Completed Features

- ✅ Overall statistics dashboard
- ✅ Date range filtering (start/end dates)
- ✅ Backlog completion tracking
- ✅ Review tasks filtering toggle
- ✅ Reviewer display and management
- ✅ Team performance visualization
- ✅ Detailed tabs: Tasks, Worklogs, Quality Issues, Daily Summary
- ✅ **Task Details Modal** with full issue information
- ✅ **Worklog Details Modal** with full comments
- ✅ **Jira Links** on task keys (opens in Jira)
- ✅ Top quality issues aggregation
- ✅ Safe null-checking for all elements
- ✅ RTL support for Persian users
- ✅ Responsive design

---

## 🎯 How This Reduces Jira Access

1. **All Information in One Place**
   - No need to open Jira to check task status
   - All quality metrics visible immediately
   - Complete team overview in one dashboard

2. **Smart Filtering**
   - Date-based analysis without Jira JQL
   - Review task tracking built-in
   - User-specific data without Jira navigation

3. **Visual Summaries**
   - Quality issues aggregated (top 5)
   - Team performance at a glance
   - Progress bars instead of manual calculation

4. **Detailed Views**
   - Modals for task details without leaving dashboard
   - Worklog details visible inline
   - Click to Jira only when needed

5. **Backup Information**
   - Tabs for when details are needed
   - Complete worklog history
   - All data in one session without context-switching

---

## 🚀 Running the Dashboard

```bash
# Install dependencies
pip install -r requirements.txt

# Configure .env with Jira credentials
cp env_example.txt .env
# Edit .env with your Jira URL and credentials

# Run the server
python web_app.py

# Access at http://localhost:5000
```

---

## 📞 Support

For issues or feature requests, check the existing documentation or modify the dashboard.js JiraDashboard class to add new rendering methods.
