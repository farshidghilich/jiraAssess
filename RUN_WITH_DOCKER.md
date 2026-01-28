# 🐳 How to Run Jira Quality Checker with Docker

## 🚀 **Quick Start (Windows)**

### **Method 1: One-Click Start**

```bash
# Double-click this file:
docker-run.bat
```

### **Method 2: Manual Commands**

```bash
# 1. Setup environment
copy env_example.txt .env
# Edit .env with your Jira credentials

# 2. Build and run
docker-compose up --build

# 3. Open browser
# Go to: http://localhost:5000
```

## 🔧 **Detailed Setup**

### **Step 1: Prerequisites**

- ✅ Docker Desktop installed and running
- ✅ Your Jira credentials ready

### **Step 2: Environment Configuration**

Create `.env` file:

```bash
JIRA_URL=https://jira.bz91.ir/
JIRA_PERSONAL_ACCESS_TOKEN=your_token_here
```

### **Step 3: Build and Run**

#### **Option A: Development Mode**

```bash
docker-compose up --build
```

- Runs in foreground
- Shows logs in terminal
- Easy to stop with Ctrl+C

#### **Option B: Background Mode**

```bash
docker-compose up -d --build
```

- Runs in background
- Use `docker-compose logs -f` to see logs
- Use `docker-compose down` to stop

#### **Option C: Production Mode (with Nginx)**

```bash
docker-compose --profile production up --build
```

- Includes Nginx reverse proxy
- Accessible on port 80
- Better for production deployment

## 🌐 **Accessing the Application**

### **Web Interface**

- **URL**: http://localhost:5000
- **Features**:
  - 📊 Interactive quality reports
  - 🔍 Project/Sprint/User filtering
  - 📈 Real-time progress tracking
  - 💾 Downloadable CSV/JSON reports

### **API Endpoints**

- `GET /` - Web interface
- `POST /api/check-quality` - Generate reports
- `GET /api/projects` - List projects
- `GET /api/sprints/<project>` - List sprints

## 📊 **What You'll Get**

### **Enhanced Quality Reports**

- ✅ **Quality Scores** (0-100%)
- 🕐 **Time Tracking** (worklogs)
- 💬 **Comments** analysis
- 📋 **Missing Fields** detection:
  - Description
  - Definition of Done (DoD)
  - Reviewer assignment
  - Acceptance Criteria

### **Comprehensive Data**

- 📈 All issues (with and without problems)
- 🔍 Detailed worklog entries
- 💭 Complete comment history
- 📊 User-specific statistics
- ⏱️ Time spent calculations

## 🛠️ **Docker Commands Reference**

### **Basic Operations**

```bash
# Start services
docker-compose up

# Start in background
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Restart services
docker-compose restart
```

### **Development Commands**

```bash
# Rebuild after code changes
docker-compose up --build

# Force rebuild
docker-compose build --no-cache

# View running containers
docker-compose ps

# Execute command in container
docker-compose exec jira-quality-checker bash
```

### **Cleanup Commands**

```bash
# Stop and remove containers
docker-compose down

# Remove volumes too
docker-compose down -v

# Clean everything
docker system prune -a
```

## 📁 **File Structure**

```
jiraAssess/
├── docker-compose.yml     # Docker services configuration
├── Dockerfile            # Application container setup
├── .env                 # Your environment variables
├── reports/             # Generated reports (persistent)
├── logs/               # Application logs (persistent)
├── web_app.py          # Flask web application
├── issue_quality_checker.py  # Enhanced quality checker
└── static/             # Web UI assets
    ├── style.css
    └── script.js
```

## 🔍 **Troubleshooting**

### **1. Port Already in Use**

```bash
# Change port in docker-compose.yml
ports:
  - "5001:5000"  # Use different port
```

### **2. Environment Variables Not Loading**

```bash
# Check .env file format (no spaces around =)
JIRA_URL=https://jira.bz91.ir/
JIRA_PERSONAL_ACCESS_TOKEN=your_token

# Restart containers
docker-compose down && docker-compose up
```

### **3. Jira Connection Issues**

```bash
# Check logs for errors
docker-compose logs jira-quality-checker

# Test connection manually
docker-compose exec jira-quality-checker python test_jira_connection.py
```

### **4. Memory Issues**

```bash
# Increase Docker memory limit in Docker Desktop settings
# Or limit processing in web interface
```

### **5. Permission Issues (Linux/Mac)**

```bash
# Fix file permissions
sudo chown -R $USER:$USER ./reports ./logs
```

## 🚀 **Production Deployment**

### **With SSL (Nginx)**

1. Place SSL certificates in `./ssl/` directory
2. Update `nginx.conf` with your domain
3. Run with production profile:

```bash
docker-compose --profile production up -d
```

### **Environment Variables for Production**

```bash
FLASK_ENV=production
FLASK_DEBUG=0
JIRA_URL=https://your-jira-domain.com/
JIRA_PERSONAL_ACCESS_TOKEN=your_production_token
```

## 📊 **Performance Optimization**

### **For Large Datasets**

- Use **limit parameter** in web interface
- Process issues in **smaller batches**
- Increase **Docker memory allocation**
- Use **background mode** for long-running reports

### **Network Optimization**

- Ensure **stable connection** to Jira
- Use **VPN** if required
- Consider **rate limiting** for API calls

## 🎯 **Example Usage**

1. **Start the application**:

   ```bash
   docker-run.bat
   ```

2. **Open web browser**: http://localhost:5000

3. **Generate a report**:

   - Select Project: `DS`
   - Select Sprint: `Sprint 41` (active)
   - Select User: `Payam Saemi`
   - Click "Generate Report"

4. **View results**:

   - Quality scores for each issue
   - Time tracking information
   - Missing fields analysis
   - Download CSV/JSON reports

5. **Access reports**:
   - Files saved in `./reports/` directory
   - Persistent across container restarts
   - Downloadable from web interface

## 🔗 **Additional Resources**

- **Web UI Guide**: `WEB_UI_SIMPLE.md`
- **Docker Deployment**: `DOCKER_DEPLOYMENT.md`
- **Quick Start**: `QUICK_START_FA.md`
- **Enhanced Features**: `ENHANCED_SUMMARY.md`
