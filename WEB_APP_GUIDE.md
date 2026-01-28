# Jira Quality Checker - Web Interface

## 🌐 Overview

A beautiful, user-friendly web interface for the Jira Quality Checker that allows team members to easily analyze task quality, worklogs, and comments without using command line tools.

## ✨ Features

### 🎯 **Easy-to-Use Interface**

- **Project Selection**: Choose from all available Jira projects
- **Sprint Filtering**: Filter by specific sprints (active sprints highlighted)
- **User Selection**: Select specific team members or analyze all users
- **Issue Limiting**: Set maximum number of issues to process

### 📊 **Comprehensive Analysis**

- **Quality Scoring**: 0-100% quality score for each issue
- **Time Tracking**: Complete worklog analysis with time spent
- **Comment Review**: All issue comments with timestamps
- **Problem Detection**: Missing DoD, reviewers, descriptions, etc.

### 📈 **Rich Reporting**

- **Interactive Tables**: Click on any issue for detailed view
- **Visual Indicators**: Color-coded quality scores and status icons
- **Quick Stats**: Total issues, problems, quality score, time spent
- **Export Options**: Download CSV and JSON reports

### 🎨 **Modern UI**

- **Responsive Design**: Works on desktop, tablet, and mobile
- **Bootstrap 5**: Modern, clean interface
- **Font Awesome Icons**: Beautiful iconography
- **Dark Mode Support**: Automatic dark/light theme detection

## 🚀 Getting Started

### 1. **Install Dependencies**

```bash
pip install flask
# or install all requirements
pip install -r requirements.txt
```

### 2. **Configure Environment**

Make sure your `.env` file contains:

```
JIRA_URL=https://your-jira-instance.com
JIRA_PERSONAL_ACCESS_TOKEN=your_token_here
```

### 3. **Start the Web Server**

**Option A: Using Batch File (Windows)**

```bash
run_web_app.bat
```

**Option B: Direct Python**

```bash
python web_app.py
```

### 4. **Access the Interface**

Open your browser and go to:

```
http://localhost:5000
```

## 🎮 How to Use

### **Step 1: Select Filters**

1. **Project**: Choose a specific project or "All Projects"
2. **Sprint**: Select a sprint (active sprints are highlighted with 🟢)
3. **User**: Pick a team member or "All Users"
4. **Limit**: Set maximum issues to analyze (default: 20)

### **Step 2: Run Analysis**

Click the **"Check Quality"** button to start the analysis.

### **Step 3: Review Results**

- **Quick Stats**: Overview of total issues, problems, and quality score
- **User Reports**: Detailed breakdown for each user
- **Issue Details**: Click any issue row for complete details

### **Step 4: Export Reports**

Download CSV or JSON reports for further analysis or sharing.

## 📱 Interface Screenshots

### **Main Dashboard**

```
┌─────────────────────────────────────────────────────────────┐
│  🔍 Jira Quality Checker                                    │
│  Check task quality, worklogs, and comments                 │
├─────────────────┬───────────────────────────────────────────┤
│ 🎛️ Filters      │ 📊 Results                               │
│                 │                                           │
│ Project: DS     │ 👤 Payam Saemi                          │
│ Sprint: 42      │ Quality: 96.7% | Time: 34h 15m          │
│ User: Payam     │                                           │
│ Limit: 20       │ ┌─────────────────────────────────────┐   │
│                 │ │ Issue    │ Quality │ Time │ Status │   │
│ [Check Quality] │ │ DS-980   │ 100%    │ 2h30m│   ✓   │   │
│                 │ │ DS-976   │ 100%    │ 9h45m│   ✓   │   │
│                 │ │ DS-966   │  90%    │ 22h  │   ⚠   │   │
│                 │ └─────────────────────────────────────┘   │
└─────────────────┴───────────────────────────────────────────┘
```

### **Issue Details Modal**

When you click on an issue, you get:

- **Quality Checks**: ✅ Description, ✅ DoD, ✅ Reviewer, ❌ AC
- **Worklogs Table**: Author, time, date, comments
- **Comments Table**: Author, date, full comment text
- **Problem List**: Specific issues found

## 🔧 Technical Details

### **Architecture**

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **UI Framework**: Bootstrap 5
- **Icons**: Font Awesome 6
- **API**: RESTful JSON endpoints

### **API Endpoints**

```
GET  /                          # Main interface
GET  /api/projects              # List all projects
GET  /api/sprints/<project>     # Get project sprints
GET  /api/users/<project>       # Get project users
POST /api/check-quality         # Run quality analysis
GET  /api/download/<filename>   # Download reports
```

### **File Structure**

```
├── web_app.py              # Flask application
├── templates/
│   └── index.html          # Main HTML template
├── static/
│   ├── style.css           # Custom CSS styles
│   └── script.js           # JavaScript functionality
├── reports/                # Generated reports
├── run_web_app.bat         # Windows startup script
└── WEB_APP_GUIDE.md        # This guide
```

## 🎨 Customization

### **Styling**

Edit `static/style.css` to customize:

- Colors and themes
- Layout and spacing
- Responsive breakpoints
- Animation effects

### **Functionality**

Edit `static/script.js` to add:

- New filters or options
- Additional visualizations
- Custom export formats
- Enhanced interactions

### **Backend**

Edit `web_app.py` to:

- Add new API endpoints
- Modify data processing
- Change export formats
- Add authentication

## 🔒 Security Considerations

### **Production Deployment**

For production use, consider:

1. **Authentication**: Add user login/authentication
2. **HTTPS**: Use SSL certificates
3. **Environment**: Set `app.run(debug=False)`
4. **Firewall**: Restrict access to authorized users
5. **Logging**: Add comprehensive logging

### **Example Production Config**

```python
if __name__ == '__main__':
    app.run(
        debug=False,
        host='0.0.0.0',
        port=5000,
        ssl_context='adhoc'  # Use proper SSL certificates
    )
```

## 🐛 Troubleshooting

### **Common Issues**

**1. "Module not found" errors**

```bash
pip install -r requirements.txt
```

**2. "Connection refused" to Jira**

- Check your `.env` file configuration
- Verify Jira URL and token
- Ensure VPN connection if required

**3. "No issues found"**

- Verify project/user selections
- Check Jira permissions
- Try with different filters

**4. Web interface not loading**

- Check if port 5000 is available
- Try a different port: `app.run(port=8080)`
- Check firewall settings

### **Debug Mode**

Enable debug mode for development:

```python
app.run(debug=True)
```

## 📞 Support

For issues or questions:

1. Check the console output for error messages
2. Verify your `.env` configuration
3. Test with command-line tools first
4. Check network connectivity to Jira

## 🎉 Benefits for Team

### **For Developers**

- **Easy Access**: No command-line knowledge required
- **Visual Interface**: Clear, intuitive design
- **Real-time Results**: Immediate feedback
- **Detailed Analysis**: Complete issue breakdown

### **For Managers**

- **Team Overview**: See all team members' quality scores
- **Time Tracking**: Understand time allocation
- **Problem Identification**: Spot issues quickly
- **Export Reports**: Share with stakeholders

### **For QA Teams**

- **Quality Metrics**: Quantified quality scores
- **Missing Elements**: Clear problem identification
- **Historical Data**: Track improvements over time
- **Bulk Analysis**: Process many issues efficiently

## 🚀 Future Enhancements

Potential improvements:

- **Dashboard**: Historical trends and charts
- **Notifications**: Email alerts for quality issues
- **Integration**: Slack/Teams notifications
- **Automation**: Scheduled quality checks
- **Templates**: Quality templates for different issue types

---

**Happy Quality Checking! 🎯**
