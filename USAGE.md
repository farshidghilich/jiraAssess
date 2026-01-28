# Jira Assessment Tool - Usage Guide

## Overview

The Jira Assessment Tool is a comprehensive Python application that analyzes Jira Data Center worklogs and timesheet data to assess comment quality and time tracking accuracy. It uses OpenAI's API to analyze comment quality and compares Jira worklogs with external timesheet data to identify discrepancies.

## Features

- **Jira Data Center Integration**: Fetches worklogs and comments from all projects in your Jira Data Center instance
- **AI-Powered Analysis**: Uses OpenAI GPT to analyze comment quality and time appropriateness
- **Timesheet Matching**: Compares Jira worklogs with Excel timesheet data
- **Discrepancy Detection**: Identifies mismatches between logged time and timesheet entries
- **Rich Reporting**: Generates detailed reports with visual summaries
- **Export Capabilities**: Exports results to CSV and text formats

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Create a `.env` file in the project root with your API credentials:

```bash
cp env_example.txt .env
```

Edit `.env` with your actual values:

```
JIRA_URL=https://your-jira.company.com
JIRA_PERSONAL_ACCESS_TOKEN=your-personal-access-token
OPENAI_API_KEY=your-openai-api-key
```

### 3. Prepare Timesheet Data

Create an Excel file with timesheet data. The tool expects columns for:
- **user**: Employee name
- **date**: Work date
- **hours**: Hours worked
- **project** (optional): Project name
- **description** (optional): Work description

Example timesheet structure:
```
user        | date       | hours | project  | description
John Doe    | 2024-01-15 | 8.0   | PROJ-001 | Development work
Jane Smith  | 2024-01-15 | 6.0   | PROJ-001 | Code review
```

## Usage

### Basic Usage

```bash
python main.py --timesheet timesheet.xlsx
```

### Advanced Options

```bash
python main.py \
  --timesheet timesheet.xlsx \
  --sheet-name "January 2024" \
  --output-dir reports \
  --time-tolerance 0.5 \
  --export-csv \
  --export-text \
  --verbose
```

### Command Line Options

- `--timesheet, -t`: Path to Excel timesheet file (required)
- `--sheet-name, -s`: Specific sheet name in Excel file (optional)
- `--output-dir, -o`: Output directory for reports (default: reports)
- `--time-tolerance`: Time tolerance in hours for discrepancy detection (default: 0.5)
- `--export-csv`: Export results to CSV file
- `--export-text`: Export detailed text report
- `--verbose, -v`: Enable verbose output

## Output

### Console Output

The tool displays:
- Overall statistics (total entries, discrepancies, quality scores)
- Time appropriateness distribution
- User-specific statistics
- Rich formatted tables and progress indicators

### Generated Reports

When using export options, the tool creates:

1. **CSV Report** (`jira_analysis_report_YYYYMMDD_HHMMSS.csv`):
   - Detailed results for each worklog entry
   - Columns: user, issue_key, date, jira_time_hours, timesheet_time_hours, time_difference, comment_quality_score, time_appropriateness, discrepancy_flag, analysis_reasoning

2. **Summary CSV** (`jira_analysis_summary_YYYYMMDD_HHMMSS.csv`):
   - Overall statistics and metrics

3. **Text Report** (`jira_analysis_report_YYYYMMDD_HHMMSS.txt`):
   - Comprehensive human-readable report
   - Detailed analysis for each entry

## Analysis Features

### Comment Quality Scoring

The tool analyzes worklog comments on a 0-10 scale:
- **0-2**: No comment or meaningless text
- **3-4**: Very vague, minimal information
- **5-6**: Somewhat descriptive but lacks detail
- **7-8**: Good description with clear details
- **9-10**: Excellent, comprehensive description

### Time Appropriateness Assessment

Based on comment quality vs. time spent:
- **Appropriate**: Time spent matches comment detail level
- **Inflated**: Time spent seems excessive for comment detail
- **Deflated**: Time spent seems insufficient for comment detail
- **Unknown**: Unable to determine appropriateness

### Discrepancy Detection

Flags discrepancies when:
- Jira time differs from timesheet time by more than tolerance threshold
- No matching timesheet entry found for a worklog
- Significant time differences detected

## Troubleshooting

### Common Issues

1. **API Authentication Errors**:
   - Verify Jira URL format (include https://)
   - Check Personal Access Token permissions
   - Ensure token hasn't expired

2. **OpenAI API Errors**:
   - Verify API key is valid
   - Check API quota and billing

3. **Timesheet Format Issues**:
   - Ensure required columns exist (user, date, hours)
   - Check date format compatibility
   - Verify numeric values in hours column

4. **No Data Found**:
   - Check Jira project permissions
   - Verify timesheet date ranges overlap with Jira data
   - Ensure user names match between systems

### Debug Mode

Use `--verbose` flag for detailed error information and debugging output.

## Sample Data

A sample timesheet file (`sample_timesheet.xlsx`) is included for testing purposes.

## Architecture

The application consists of several modules:

- **config.py**: Configuration management
- **models.py**: Data models and schemas
- **jira_client.py**: Jira API integration
- **openai_analyzer.py**: AI-powered comment analysis
- **timesheet_processor.py**: Excel data processing
- **data_matcher.py**: Data matching and comparison logic
- **report_generator.py**: Report generation and export
- **main.py**: CLI interface and main application

## Contributing

To extend the tool:

1. Add new analysis features in `openai_analyzer.py`
2. Extend data models in `models.py`
3. Add new export formats in `report_generator.py`
4. Enhance matching logic in `data_matcher.py`

## License

This tool is provided as-is for internal use. Ensure compliance with your organization's data handling policies when processing sensitive worklog and timesheet data.
