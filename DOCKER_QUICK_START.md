# 🐳 Docker Quick Start Guide

## Prerequisites

1. **Docker Desktop** installed and running
2. **Environment file** configured

## Step 1: Setup Environment

Copy your environment variables:

```bash
copy env_example.txt .env
```

Edit `.env` file with your Jira credentials:

```
JIRA_URL=https://jira.bz91.ir/
JIRA_TOKEN=your_token_here
JIRA_USERNAME=your_username
JIRA_PASSWORD=your_password
```

## Step 2: Build and Run

### Option A: Simple Web App

```bash
docker-compose up --build
```

### Option B: With Production Setup (Nginx)

```bash
docker-compose --profile production up --build
```

### Option C: Background Mode

```bash
docker-compose up -d --build
```

## Step 3: Access the Application

- **Web Interface**: http://localhost:5000
- **With Nginx**: http://localhost (port 80)

## Step 4: Using the Web Interface

1. **Select Project**: Choose from dropdown (e.g., DS)
2. **Select Sprint**: Choose active sprint (e.g., Sprint 41)
3. **Select User**: Choose user or leave empty for all
4. **Click "Generate Report"**

## Step 5: View Results

The web interface will show:

- ✅ **Quality Scores** for each issue
- 📊 **Time Tracking** (worklogs)
- 💬 **Comments** count
- 📋 **Missing Fields** (Description, DoD, Reviewer, AC)
- 📈 **Overall Statistics**

## Docker Commands

### View Logs

```bash
docker-compose logs -f
```

### Stop Services

```bash
docker-compose down
```

### Rebuild After Changes

```bash
docker-compose down
docker-compose up --build
```

### Clean Everything

```bash
docker-compose down -v
docker system prune -a
```

## Troubleshooting

### 1. Port Already in Use

```bash
# Change port in docker-compose.yml
ports:
  - "5001:5000"  # Use port 5001 instead
```

### 2. Environment Variables Not Working

```bash
# Check .env file exists and has correct format
cat .env
```

### 3. Jira Connection Issues

```bash
# Check logs for connection errors
docker-compose logs jira-quality-checker
```

### 4. Permission Issues (Linux/Mac)

```bash
# Fix permissions for reports directory
sudo chown -R $USER:$USER ./reports
```

## Production Deployment

For production with SSL:

1. **Setup SSL certificates** in `./ssl/` directory
2. **Configure nginx.conf** with your domain
3. **Run with production profile**:

```bash
docker-compose --profile production up -d
```

## File Persistence

Reports are automatically saved to:

- **Host**: `./reports/` directory
- **Container**: `/app/reports/` directory

All generated CSV and JSON files will persist even after container restart.

## Performance Tips

1. **Limit Issues**: Use the limit parameter for large datasets
2. **Batch Processing**: The app automatically processes issues in batches
3. **Memory**: Increase Docker memory limit if processing many issues
4. **Network**: Ensure stable connection to Jira server

## API Endpoints (for developers)

- `GET /` - Web interface
- `POST /api/check-quality` - Generate quality report
- `GET /api/projects` - List projects
- `GET /api/sprints/<project>` - List sprints for project
- `GET /reports/<filename>` - Download generated reports
