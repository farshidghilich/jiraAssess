# Dashboard Quick Start Guide

## 🎯 What This Tool Does

Provides a comprehensive view of your Jira project's health and team status **without needing to access Jira directly**.

---

## ⚡ Quick Start (30 seconds)

1. **Load the Dashboard**
   - Navigate to `http://localhost:5000`
   - Flask server will display: "Starting Jira Quality Checker Web Interface..."

2. **Select Filters** (Optional)
   - Project: Choose from dropdown (required to load other data)
   - Sprint: Optional - specific sprint or all
   - User: Optional - specific team member or all
   - Dates: Optional - leave blank for all time

3. **Click Generate**
   - Dashboard loads with 4 stats cards
   - Scroll to see team performance and tabs

4. **Explore Tabs**
   - **Tasks**: All issues in table format
   - **Daily Summary**: Activity by date
   - **Worklogs**: Time entries with comments
   - **Quality Issues**: Problems found by issue

---

## 📊 Understanding the Dashboard

### Top Stats (4 Cards)

| Card            | Shows                   | Useful For           |
| --------------- | ----------------------- | -------------------- |
| Total Tasks     | Sum of all issues       | Project scope        |
| Quality Score   | Average quality %       | Overall health       |
| Completion Rate | % tasks in "Done"       | Sprint progress      |
| Review Tasks    | Issues needing approval | Bottleneck detection |

### Top Quality Issues

Shows the **most common problems** across all tasks:

- Example: Missing acceptance criteria (appears in 5 tasks)
- Example: No description (appears in 3 tasks)
- Helps identify where to focus training

### Team Performance Grid

Each person shows:

- Quality %: Are their tasks well-documented?
- Completion %: How many tasks are they finishing?
- Comparison: Easily spot who needs help

---

## 🔍 Common Workflows

### "Show me this week's progress"

```
1. Select Project
2. Set Start Date: Monday of this week
3. Set End Date: Today
4. Click Generate
5. Check "Completion Rate" in stats
6. View "Daily Summary" tab to see daily trends
```

### "I need to review these tasks"

```
1. Select Project
2. Check "Show only my review tasks" ✓
3. Click Generate
4. See all issues assigned to you for review
5. Check the "Quality Issues" tab to see what needs fixing
```

### "Track my team's quality"

```
1. Select Project
2. Select Sprint
3. Leave User blank (see all team)
4. Click Generate
5. Check "Quality Score" in stats
6. Scroll to "Top Quality Issues" to see patterns
7. Click into "Tasks" tab for details
```

### "See individual performance"

```
1. Select Project
2. Select User (e.g., "Farshid GhelichKhani")
3. Set Date Range (e.g., last 30 days)
4. Click Generate
5. View their stats and detailed tabs
```

---

## 💡 Pro Tips

### Date Range Magic

- Leave dates blank = **All time data**
- Start Date only = From that date onwards
- Both dates = Specific period (week/month)
- **Affects**: Worklogs, backlog completion %, everything

### Using Filters Together

- **Project + User + Week dates** = Individual weekly report
- **Project + Review_mode** = My approval queue
- **Project + Sprint** = Current iteration health
- **All defaults** = Full team overview

### Tab Navigation

- **Tasks tab**: See all issues and their quality
- **Daily Summary**: Identify busy days or slowdowns
- **Worklogs**: Verify time tracking accuracy
- **Quality Issues**: Spot training needs

### Quality Score Colors

- 🟢 **Green (90+%)**: Well-documented, ready to go
- 🟡 **Yellow (70-89%)**: Needs minor fixes
- 🔴 **Red (<70%)**: Significant issues to address

---

## ❓ FAQ

### Q: Why do I need this instead of Jira?

**A:** This shows what matters:

- Overall health at a glance
- Team comparison instantly
- No need to navigate Jira menus
- Date-based analysis without JQL knowledge

### Q: Do I need to log into Jira?

**A:** No! The app uses backend credentials from `.env` file. You just view the dashboard.

### Q: Can I use this offline?

**A:** Only if Jira is accessible. The app fetches live data from your Jira instance.

### Q: How often does data update?

**A:** Every time you click "Generate". No auto-refresh (by design, to avoid server load).

### Q: What if I select both User and Review_mode?

**A:** Shows only issues where that specific user is a reviewer. Great for tracking their approval queue.

### Q: Can I export this data?

**A:** Data comes from the browser - use browser's Print/PDF feature or copy from tables.

---

## 🛠️ Troubleshooting

### "Server Error" or "Network Error"

- Check: Is Flask running? (`python web_app.py` should show "Running on...")
- Check: Is `.env` configured with Jira credentials?
- Check: Can you access Jira directly?

### "No Projects Found"

- Check: `.env` has correct JIRA_URL, JIRA_USERNAME, JIRA_PASSWORD
- Check: Your Jira account has API access
- Try: Click "Generate" without filters

### "Some tabs show no data"

- This is normal! Not every issue has worklogs or quality issues
- Use "All Sprints" and "All Users" to see more data
- Check Daily Summary to verify data exists

### Dashboard appears blank after clicking Generate

- Check: Flask console for error messages
- Try: Refresh page with F5
- Try: Select different project/sprint combo

---

## 📈 Dashboard Metrics Explained

### Overall Quality Score

**How it's calculated:**

- Average of all issue quality_score values
- Based on: Description ✓, DoD ✓, Acceptance Criteria ✓, Reviewer ✓
- Range: 0-100%

### Backlog Completion Percentage

**How it's calculated:**

- Count of issues in "Done" status within date range
- Divided by total issues for that team member
- Range: 0-100%

### Quality Issues Count

**How it's calculated:**

- Counts problems found by the quality checker
- Examples: Missing description, no reviewer assigned
- Aggregated across all issues

---

## 🎓 Learning Path

### Beginner (Day 1)

1. Load dashboard with no filters
2. Understand the 4 stat cards
3. Browse the Tasks tab

### Intermediate (Day 2-3)

1. Select a User and view their details
2. Use date ranges to see weekly progress
3. Check Daily Summary for patterns

### Advanced (Day 4+)

1. Use Project + Sprint for iteration health
2. Use Review_mode to track approvals
3. Compare quality across team members
4. Identify training opportunities

---

## 📞 Getting Help

- **File Location**: `/c:/Users/Farshid/Desktop/proj/jiraAssess/`
- **Main Files**:
  - `web_app.py` - Start here
  - `templates/dashboard.html` - UI layout
  - `static/dashboard.js` - Dashboard logic
  - `DASHBOARD_FEATURES.md` - Full documentation

- **Server Log**: Check Flask output for error messages
- **Browser Console**: F12 > Console for JavaScript errors

---

## ✨ Summary

You now have a **personal Jira dashboard** that shows:

- ✅ Team performance overview
- ✅ Quality trends
- ✅ Completion tracking
- ✅ Individual details
- ✅ All without touching Jira

**Start with filters** → **Review stats** → **Click tabs for details** → **Identify improvements** → **Done!**
