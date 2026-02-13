# Quick Reference - Using the Updated Jira Dashboard

## New & Improved Features Overview

### 1. Review Mode (Fixed ✅)

**What Changed:** Now requires user selection first

**How to Use:**

1. Select a **User** from the "User" dropdown
2. Select your **Project**
3. (Optional) Select **Sprint** OR **Date Range**
4. Click the **"Show only my review tasks"** checkbox
5. Click **Generate**

Result: Dashboard shows only tasks that the selected user needs to review

---

### 2. Jira Links (Fixed ✅)

**What Changed:** "Open in Jira" button now works correctly

**How to Use:**

1. Click on any task in the **Tasks** tab
2. Task details modal opens
3. Click the **"Open in Jira"** button
4. Browser opens task in Jira in a new tab

Result: You're taken directly to the issue in your Jira instance

---

### 3. Sprint vs. Date Range (Fixed ✅)

**What Changed:** Can't select both anymore - one or the other

**How to Use:**

**Option A - By Sprint:**

1. Select **Project**
2. Select **Sprint** from dropdown
3. Date fields automatically disable (grayed out)
4. Click **Generate**

**Option B - By Date Range:**

1. Select **Project**
2. Select **Start Date**
3. Select **End Date**
4. Sprint field automatically disables (grayed out)
5. Click **Generate**

Result: Clear filter selection, no conflicting criteria

---

### 4. Logs Display (Fixed ✅)

**What Changed:** Better table styling, proper text display

**Improvements:**

- Comments show truncated with "..."
- Hover over comment to see full text in tooltip
- Table rows highlight on hover (blue tint)
- Better alignment and spacing
- Works with Persian/RTL text
- Easy to click and view full details

**How to Use:**

1. Click **Worklogs** tab
2. Click any worklog row to see full comment in modal
3. See all worklog details: Author, Date, Time, Full Comment

---

### 5. Statistics Tab (New! 🆕)

**What Changed:** New analytics dashboard added

**What You See:**

1. **Summary Cards** (Top Row)
   - Total Tasks count
   - Average Quality Score % (color coded)
   - Total Quality Issues found
   - Number of team members

2. **Tasks by Status** (Left Chart)
   - Visual breakdown of task statuses
   - Progress bars showing count per status
   - Example: To Do (5), In Progress (8), Done (12)

3. **Quality Score Distribution** (Right Chart)
   - Excellent (90+%) - Green
   - Good (70-89%) - Blue
   - Fair (50-69%) - Orange
   - Poor (<50%) - Red
   - Shows count and progress bars

4. **Team Performance Table** (Bottom)
   - Each team member's row shows:
     - Name
     - Number of tasks
     - Average quality score (with color badge)
     - Total time spent
     - Quality issues found

**How to Use:**

1. Generate a report (select project/filters and click Generate)
2. Click the **Statistics** tab
3. Review team metrics and performance indicators
4. Identify trends and quality patterns

---

### 6. CSV Export (New! 🆕)

**What Changed:** Can now export data for use in Excel, Google Sheets, etc.

**What Gets Exported:**

- Username
- Issue Key
- Status
- Quality Score
- Number of Quality Issues
- Time Spent
- Assignee
- Reviewers

**File Format:**

- Filename: `jira-quality-report-YYYY-MM-DD.csv`
- Opens in: Excel, Google Sheets, or any spreadsheet app
- Format: Comma-separated values

**How to Use:**

1. Generate a report (select filters and click Generate)
2. Click the **"Export CSV"** button (in the tab navigation bar)
3. File downloads to your Downloads folder
4. Open in Excel or Google Sheets
5. Use for further analysis, charts, or sharing

**Example Use Cases:**

- Send report to management
- Create pivot tables for deeper analysis
- Track quality trends over time
- Compare team member performance

---

## Form Validation (Enhanced ✅)

The dashboard now validates your input before generating:

**Required Fields:**

- ✓ **Project** must be selected
- ✓ Either **Sprint** OR **Date Range** (both disabled if you pick one)
- ✓ If dates: both Start and End dates required
- ✓ If Review Mode: User must be selected

**Error Messages:**

- "Please select a Project"
- "Please select either a Sprint OR a Date Range"
- "Both dates required" (if one date missing)
- "Please select a User before enabling Review Mode"

---

## Table Improvements (Visual)

### Before & After:

**Comments Column:**

- ❌ Before: Truncated to 40 chars with no way to see full text
- ✅ After: Shows ellipsis (...), hover to see full text, click to see in modal

**Row Interactions:**

- ❌ Before: Plain white rows, no feedback on hover
- ✅ After: Rows highlight when hovering, cursor changes to pointer

**Alignment:**

- ❌ Before: Poor alignment with Persian text
- ✅ After: Proper right-to-left (RTL) alignment for Persian text

**Visual Design:**

- ❌ Before: Minimal borders, hard to distinguish rows
- ✅ After: Clear borders, good padding, professional appearance

---

## Tips & Tricks

### Productivity Tips:

1. **Export Weekly Reports:** Generate reports and export CSV each Friday
2. **Monitor Quality Trends:** Check Statistics tab to see quality improving/declining
3. **Team Workload:** Use Statistics to balance task distribution among team members
4. **Review Tracking:** Use Review Mode to see your pending review tasks

### Keyboard Shortcuts:

- After generating, press **Tab** to navigate between tabs
- **Enter** key submits the filter form

### Responsive Design:

- Works on desktop, tablet, and mobile
- Tables automatically adjust column width on small screens
- All modals responsive and mobile-friendly

---

## Troubleshooting

**Issue: "Show only my review tasks" toggle resets**

- Solution: Make sure you select a User first, then toggle the checkbox

**Issue: Jira link opens wrong page**

- Solution: Make sure your `.env` file has correct JIRA_URL configured

**Issue: Date range disabled when I select sprint**

- Solution: Clear the sprint selection to enable dates again (this is intentional)

**Issue: CSV file opens with wrong encoding**

- Solution: In Excel: Open as CSV, choose UTF-8 encoding during import

**Issue: Statistics tab shows no data**

- Solution: Generate a report first, then click Statistics tab

---

## Feature Comparison

| Feature     | Before             | After                     |
| ----------- | ------------------ | ------------------------- |
| Review Mode | ❌ Broken          | ✅ Works (requires user)  |
| Jira Links  | ❌ Wrong URL       | ✅ Correct URL in new tab |
| Sprint/Date | ❌ Both selectable | ✅ Mutual exclusive       |
| Tables      | ❌ Poor styling    | ✅ Professional design    |
| Analytics   | ❌ None            | ✅ Full statistics        |
| Data Export | ❌ None            | ✅ CSV export             |
| Validation  | ❌ Minimal         | ✅ Comprehensive          |

---

## Next Steps

1. **Generate your first report** with the fixed filters
2. **Check the Statistics tab** for team insights
3. **Export to CSV** and share with stakeholders
4. **Use Review Mode** to track pending reviews
5. **Monitor quality trends** regularly

Happy reporting! 📊
