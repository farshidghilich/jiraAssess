# Fixed Issues - October 26, 2025

## Problem

All reports were showing **"Reviewer not assigned"** (has_reviewer: false) even when reviewers were actually assigned in Jira.

## Root Cause

The `issue_quality_checker.py` was checking for wrong custom field IDs:

- Old fields: `customfield_10200`, `customfield_10201` (didn't exist in your Jira)
- Actual fields in your Jira:
  - `customfield_10400` - Single Reviewer field
  - `customfield_10600` - Multiple Reviewers field (list)

## Solution

### 1. Discovered Actual Field IDs

Created `inspect_fields_simple.py` to inspect real Jira issues and found:

- **customfield_10400**: Single reviewer (User object)
- **customfield_10600**: Multiple reviewers (List of User objects)

Example from DS-980:

```
customfield_10400: User: Amir Hossein Masoum
customfield_10600: Users: Mohammad Roodbari, Saeed Samiei
```

### 2. Updated issue_quality_checker.py

**Line 39-47**: Added correct field IDs:

```python
self.reviewer_field_names = [
    'customfield_10400',  # Single Reviewer field
    'customfield_10600',  # Multiple Reviewers field
    'customfield_10200',  # Fallback
    'customfield_10201',  # Fallback
    'reviewer',
    'reviewers',
    'code reviewer'
]
```

**Line 123-147**: Improved reviewer detection logic:

```python
def check_reviewer(self, issue_data: Dict[str, Any]) -> bool:
    """Check for Reviewer existence."""
    fields = issue_data.get('fields', {})

    for field_name in self.reviewer_field_names:
        field_value = fields.get(field_name)
        if field_value:
            # Check for single user (dict)
            if isinstance(field_value, dict):
                if field_value.get('name') or field_value.get('displayName') or field_value.get('accountId'):
                    return True
            # Check for multiple users (list)
            elif isinstance(field_value, list) and len(field_value) > 0:
                for item in field_value:
                    if isinstance(item, dict):
                        if item.get('name') or item.get('displayName') or item.get('accountId'):
                            return True
                    elif isinstance(item, str) and len(item.strip()) > 0:
                        return True
            # Check for string
            elif isinstance(field_value, str) and len(field_value.strip()) > 0:
                return True

    return False
```

### 3. Updated check_user_tasks.py

**Line 59-77**: Fixed sprint fetching to include **active** and **future** sprints:

```python
response = await client.get(
    f"{base_url}/board/{board_id}/sprint",
    headers=headers,
    params={
        "maxResults": 100,
        "state": "active,future,closed"  # Get all sprint states
    }
)

# Sort: active first, then future, then closed
active = [s for s in sprints if s.get('state') == 'active']
future = [s for s in sprints if s.get('state') == 'future']
closed = [s for s in sprints if s.get('state') == 'closed']
closed.sort(key=lambda x: x.get('id', 0), reverse=True)

return active + future + closed
```

**Line 242-261**: Added highlighting for active sprints in the display:

```python
for idx, sprint in enumerate(sprints[:30], 1):
    state = sprint.get('state', 'N/A')
    sprint_name = sprint.get('name', 'N/A')

    # Highlight active sprint
    if state == 'active':
        sprint_name = f"[bold green]>>> {sprint_name} <<<[/bold green]"
        state = "[bold green]ACTIVE[/bold green]"
    elif state == 'future':
        state = "[blue]FUTURE[/blue]"
    else:
        state = "[dim]closed[/dim]"
```

## Results

### Before Fix

```
DS-980: 70% (Missing: Reviewer, Acceptance Criteria)
DS-976: 70% (Missing: Reviewer, Acceptance Criteria)
DS-761: 70% (Missing: Reviewer, Acceptance Criteria)
DS-580: 70% (Missing: Reviewer, Acceptance Criteria)
```

### After Fix

```
DS-980: 100% ✅ (All fields complete)
DS-976: 100% ✅ (All fields complete)
DS-761: 100% ✅ (All fields complete)
DS-580: 100% ✅ (All fields complete)
```

## Testing

Run these commands to verify:

```bash
# Test single issue
python test_single_issue.py

# Test user report
python test_check_user.py

# Interactive mode (with sprint 41 visible)
python check_user_tasks.py

# Command-line mode
python check_user_simple.py --project DS --user "Payam Saemi"
```

## New Tools Created

1. **inspect_fields_simple.py**: Inspect any Jira issue to see all custom fields

   ```bash
   python inspect_fields_simple.py DS-980
   ```

2. **test_single_issue.py**: Test quality check on a single issue

   ```bash
   python test_single_issue.py
   ```

3. **test_check_user.py**: Test full user report generation
   ```bash
   python test_check_user.py
   ```

## Notes

- DoD (Definition of Done) and Acceptance Criteria are correctly detected in the description field
- The tool now properly detects both single and multiple reviewers
- Sprint 41 (active sprint) now appears at the top of the sprint list with highlighting
- All messages in check_user_tasks.py are in English for PowerShell compatibility
