# Project Structure Guide

## 📁 Clean Project Organization

```
jiraAssess/
├── 📄 web_app.py                      # Main Flask application (START HERE)
├── 📄 requirements.txt                # Python dependencies
├── 📄 .env                            # Configuration (Jira credentials)
├── 📄 env_example.txt                 # Example environment variables
│
├── 📁 docs/                           # 📚 DOCUMENTATION (Read these!)
│   ├── README.md                      # Documentation overview
│   ├── DASHBOARD_FEATURES.md          # Complete feature documentation
│   └── QUICK_START.md                 # Quick start guide
│
├── 📁 templates/                      # HTML templates
│   ├── dashboard.html                 # Main dashboard UI
│   └── index.html                     # Legacy dashboard (for /old route)
│
├── 📁 static/                         # JavaScript & CSS
│   ├── dashboard.js                   # Main dashboard logic (650+ lines)
│   ├── script.js                      # Legacy JavaScript
│   └── style.css                      # Styling
│
├── 📁 src/                            # Core application logic
│   ├── config.py                      # Configuration management
│   ├── models.py                      # Pydantic data models
│   ├── jira_client.py                 # Jira API wrapper
│   ├── issue_quality_checker.py       # Quality analysis engine
│   ├── check_user_tasks.py            # User & task retrieval
│   └── report_sender.py               # Report generation
│
├── 📁 reports/                        # Generated reports (outputs)
│
├── 📁 archived/                       # Deprecated/unused files (can be deleted)
│   └── [old test files]
│
└── 📁 .git/                           # Git repository

```

---

## 🚀 How to Start

1. **Review Documentation** (5 min)

   ```
   Read: docs/QUICK_START.md
   ```

2. **Configure Environment** (2 min)

   ```bash
   cp env_example.txt .env
   # Edit .env with your Jira credentials
   ```

3. **Install Dependencies** (1 min)

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Server** (immediate)
   ```bash
   python web_app.py
   # Open http://localhost:5000
   ```

---

## 🎯 Core Files Explained

### `web_app.py` (Main Application)

- Flask web server with REST API endpoints
- Serves the dashboard HTML
- Handles project/sprint/user data loading
- Orchestrates quality checking and reporting
- **Start here** to understand the application

### `static/dashboard.js` (Frontend Logic)

- JiraDashboard class (650+ lines)
- Loads filter options and renders charts
- Handles task details and worklog modals
- Manages date filtering and review mode
- **Modify this** to add UI features

### `templates/dashboard.html` (Dashboard Layout)

- Bootstrap 5 responsive layout
- Filter section with date inputs
- Stats cards, team performance grid
- Tabbed interface (Tasks, Daily Summary, Worklogs, Quality)
- Modals for task and worklog details
- **Modify this** to change layout or add new sections

### `issue_quality_checker.py` (Quality Analysis)

- Analyzes Jira issues for quality problems
- Checks: Description, DoD, Acceptance Criteria, Reviewers
- Calculates quality scores
- Extracts worklog and reviewer data
- **Modify this** to add new quality checks

### `config.py` (Configuration)

- Loads environment variables
- Sets Jira URL, credentials, timeouts
- Centralizes configuration management
- **Modify this** to add new config options

### `models.py` (Data Models)

- Pydantic models for type safety
- IssueQualityCheck, UserIssueReport, etc.
- Serializes to JSON for API responses
- **Modify this** to add new data fields

---

## 📊 Key Endpoints

| Endpoint                 | Method   | Purpose            |
| ------------------------ | -------- | ------------------ |
| `/`                      | GET      | Main dashboard     |
| `/api/config`            | GET      | Jira configuration |
| `/api/projects`          | GET      | List projects      |
| `/api/sprints/<project>` | GET      | List sprints       |
| `/api/users/<project>`   | GET      | List team members  |
| `/api/check-quality`     | GET/POST | Quality analysis   |

---

## 🔄 Data Flow

```
1. User opens http://localhost:5000
   ↓
2. Flask serves dashboard.html
   ↓
3. JavaScript loads filter options from API
   - /api/projects
   - /api/sprints
   - /api/users
   ↓
4. User selects filters and clicks Generate
   ↓
5. JavaScript calls /api/check-quality with parameters
   ↓
6. Flask backend:
   a. Loads user issues from Jira
   b. Runs quality checks
   c. Calculates statistics
   d. Returns JSON with results
   ↓
7. JavaScript renders dashboard
   - Stats cards
   - Team performance
   - Tabs (Tasks, Worklogs, Quality)
   ↓
8. User clicks interactive elements
   - Click task → shows modal with details
   - Click worklog → shows full comment
   - Click Jira link → opens in Jira
```

---

## 🎓 Feature Implementation Guide

### Adding a New Quality Check

1. Edit `issue_quality_checker.py`
2. Add check logic in `check_issue()` method
3. Add field to `IssueQualityCheck` in `models.py`
4. Update dashboard display in `dashboard.js`

### Adding a New Dashboard Tab

1. Add tab HTML in `templates/dashboard.html`
2. Create render method in `static/dashboard.js`
3. Call render method from `renderDashboard()`
4. Add corresponding data collection in API

### Adding a New API Endpoint

1. Create async function in appropriate module
2. Add sync wrapper in `web_app.py`
3. Register route with `@app.route()`
4. Call from JavaScript in `dashboard.js`

---

## 📈 Performance Considerations

- Dashboard fetches data on demand (no auto-refresh)
- Date range filtering reduces data transferred
- Limit parameter (default 500) controls issue count
- Asyncio enables parallel Jira API calls
- Frontend tabs prevent rendering all data at once

---

## 🔒 Security Notes

- Jira credentials stored in `.env` (not in code)
- Backend handles all Jira authentication
- Frontend never sees raw credentials
- API endpoints validate input parameters
- CORS enabled for frontend communication

---

## 🐛 Debugging Tips

1. **Flask Errors**: Check terminal output

   ```
   python web_app.py
   # Look for traceback messages
   ```

2. **JavaScript Errors**: Open Browser DevTools

   ```
   F12 → Console tab → Look for red errors
   ```

3. **API Issues**: Check Network tab

   ```
   F12 → Network tab → Click API calls to see response
   ```

4. **Data Problems**: Use print() in Python
   ```python
   # Add to web_app.py or issue_quality_checker.py
   print(f"Debug info: {variable}")
   ```

---

## 🚀 Deployment (Future)

When ready for production:

1. Use WSGI server (Gunicorn) instead of Flask dev server
2. Set DEBUG=False in config
3. Use HTTPS instead of HTTP
4. Store credentials in secure vault
5. Add rate limiting on API endpoints
6. Use database for caching instead of memory

---

## 📞 Module Responsibilities

| Module                   | Responsibility                      |
| ------------------------ | ----------------------------------- |
| web_app.py               | Route requests, orchestrate logic   |
| dashboard.js             | Render UI, handle user interactions |
| issue_quality_checker.py | Analyze issue quality               |
| check_user_tasks.py      | Fetch data from Jira                |
| jira_client.py           | Make Jira API calls                 |
| config.py                | Load environment variables          |
| models.py                | Define data structures              |
| report_sender.py         | Generate reports                    |

---

## 📝 File Naming Conventions

- Python files: `snake_case` (e.g., `web_app.py`)
- JavaScript files: `camelCase` (e.g., `dashboard.js`)
- Classes: `PascalCase` (e.g., `JiraDashboard`)
- Endpoints: `kebab-case` (e.g., `/api/check-quality`)
- HTML elements: `kebab-case` (e.g., `id="task-details"`)

---

## 🎯 Next Steps

1. **Explore the Code**: Read main files in this order:
   - `web_app.py` (understand flow)
   - `static/dashboard.js` (see what's rendered)
   - `templates/dashboard.html` (understand layout)
   - `issue_quality_checker.py` (see quality logic)

2. **Test the Dashboard**:
   - Select a project
   - Filter by sprint/user
   - Click task names
   - Click worklog rows
   - Try "Open in Jira"

3. **Make Customizations**:
   - Add company logo
   - Change colors
   - Add new quality checks
   - Modify metrics
   - Add new tabs

4. **Monitor Performance**:
   - Check API response times
   - Verify Jira connection stability
   - Monitor server logs
   - Handle errors gracefully

---

## 📖 Additional Resources

- Flask Documentation: https://flask.palletsprojects.com/
- Bootstrap 5: https://getbootstrap.com/docs/5.1/
- Jira API: https://developer.atlassian.com/cloud/jira/platform/rest/v2/
- Pydantic: https://docs.pydantic.dev/latest/
