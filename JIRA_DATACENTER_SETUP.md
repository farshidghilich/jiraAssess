# Jira Data Center API Authentication Guide

## Overview

This application is designed specifically for **Jira Data Center** and uses **Personal Access Tokens (PATs)** for authentication. This guide will walk you through setting up authentication for your Jira Data Center instance.

## Step 1: Generate a Personal Access Token

### Method 1: Through Jira UI (Recommended)

1. **Log into your Jira Data Center instance**
   - Navigate to your Jira URL (e.g., `https://your-jira.company.com`)

2. **Access Personal Access Tokens**
   - Click on your profile icon in the top-right corner
   - Select **"Profile"** from the dropdown menu
   - In the left navigation panel, click **"Personal Access Tokens"**

3. **Create a New Token**
   - Click the **"Create token"** button
   - Provide a descriptive name (e.g., "Jira Assessment Tool")
   - Set an expiration date (optional but recommended)
   - Define the necessary scopes/permissions:
     - **Read projects**: Required to fetch project data
     - **Read issues**: Required to fetch worklogs and comments
     - **Read worklogs**: Required to access worklog data
   - Click **"Create"**

4. **Copy and Store the Token**
   - The token will be displayed only once
   - Copy it immediately and store it securely
   - **Important**: You cannot retrieve the token again if lost

### Method 2: Through REST API (Advanced)

If your Jira instance supports it, you can create PATs via API:

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -u "username:password" \
  -d '{
    "name": "Jira Assessment Tool",
    "expiration": "2024-12-31"
  }' \
  "https://your-jira.company.com/rest/api/3/personal-access-token"
```

## Step 2: Configure Your Application

### Option A: Environment File (.env)

1. **Copy the example configuration**:
   ```bash
   cp env_example.txt .env
   ```

2. **Edit the .env file** with your settings:
   ```bash
   # Jira Data Center Configuration
   JIRA_URL=https://your-jira.company.com
   JIRA_PERSONAL_ACCESS_TOKEN=your-personal-access-token-here
   
   # OpenAI Configuration
   OPENAI_API_KEY=your-openai-api-key
   ```

### Option B: Environment Variables

Set the environment variables directly:

```bash
export JIRA_URL="https://your-jira.company.com"
export JIRA_PERSONAL_ACCESS_TOKEN="your-personal-access-token-here"
export OPENAI_API_KEY="your-openai-api-key"
```

## Step 3: Test Your Configuration

### Quick Test Script

Create a test file to verify your authentication:

```python
# test_auth.py
import asyncio
from jira_client import JiraClient

async def test_auth():
    try:
        client = JiraClient()
        projects = await client.get_all_projects()
        print(f"✅ Authentication successful! Found {len(projects)} projects.")
        for project in projects[:3]:  # Show first 3 projects
            print(f"  - {project['name']} ({project['key']})")
    except Exception as e:
        print(f"❌ Authentication failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_auth())
```

Run the test:
```bash
python test_auth.py
```

## Step 4: Run the Application

Once authentication is working, run the main application:

```bash
python main.py --timesheet sample_timesheet.xlsx --export-csv --export-text
```

## Troubleshooting

### Common Issues

1. **"Missing required environment variables"**
   - Verify `JIRA_PERSONAL_ACCESS_TOKEN` is provided
   - Check that `.env` file exists and is properly formatted

2. **"401 Unauthorized"**
   - Verify the Personal Access Token is correct
   - Check if the token has expired
   - Ensure the token has necessary permissions

3. **"403 Forbidden"**
   - The token may not have sufficient permissions
   - Contact your Jira administrator to verify token scopes

4. **"Connection refused" or "Network error"**
   - Verify the JIRA_URL is correct
   - Check if your network can access the Jira instance
   - Ensure the URL doesn't have a trailing slash

### Permission Requirements

Your Personal Access Token needs these permissions:
- **Read projects** - To fetch project information
- **Read issues** - To access issue data
- **Read worklogs** - To fetch worklog entries
- **Read comments** - To access issue comments

### Security Best Practices

1. **Token Storage**:
   - Never commit tokens to version control
   - Use environment variables or secure configuration files
   - Consider using a secrets management system for production

2. **Token Rotation**:
   - Set expiration dates on tokens
   - Regularly rotate tokens
   - Monitor token usage

3. **Least Privilege**:
   - Only grant necessary permissions
   - Use separate tokens for different applications
   - Regularly review token permissions

## Alternative Authentication Methods

If Personal Access Tokens are not available in your Jira Data Center version, you may need to use:

1. **Basic Authentication** (username/password) - Less secure
2. **OAuth 2.0** - If configured by your administrator
3. **API Keys** - If available in your Jira version

Contact your Jira administrator for the appropriate authentication method for your specific Data Center version.

## Support

If you encounter issues:
1. Check the Jira Data Center documentation for your version
2. Contact your Jira administrator
3. Verify your Jira instance supports Personal Access Tokens
4. Check the application logs for detailed error messages
