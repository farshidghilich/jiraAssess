# Jira Assessment Tool

A Python application that analyzes Jira Data Center worklogs and timesheet data to assess comment quality and time tracking accuracy.

## Features

- Fetches worklogs and comments from Jira Data Center REST API
- Analyzes comment quality using OpenAI API
- Compares Jira worklogs with external timesheet data
- Generates comprehensive reports with discrepancy flags

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file with your API credentials:
```
JIRA_URL=https://your-jira.company.com
JIRA_PERSONAL_ACCESS_TOKEN=your-personal-access-token
OPENAI_API_KEY=your-openai-api-key
```

See `JIRA_DATACENTER_SETUP.md` for detailed setup instructions.

3. Test your configuration:
```bash
python test_auth.py
```

4. Run the application:
```bash
python main.py --timesheet timesheet.xlsx
```

## Usage

```bash
python main.py --help
```
