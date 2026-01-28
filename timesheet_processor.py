import pandas as pd
from datetime import datetime
from typing import List, Optional, Dict, Any
from pathlib import Path
from rich.console import Console

from models import TimesheetEntry

console = Console()

class TimesheetProcessor:
    """Processes Excel timesheet data."""
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise FileNotFoundError(f"Timesheet file not found: {file_path}")
    
    def load_timesheet(self, sheet_name: Optional[str] = None) -> pd.DataFrame:
        """Load timesheet data from Excel file."""
        try:
            if sheet_name:
                df = pd.read_excel(self.file_path, sheet_name=sheet_name)
            else:
                df = pd.read_excel(self.file_path)
            
            console.print(f"[green]Loaded timesheet with {len(df)} rows[/green]")
            console.print(f"Columns: {list(df.columns)}")
            
            return df
        except Exception as e:
            console.print(f"[red]Error loading timesheet: {e}[/red]")
            raise
    
    def normalize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize column names to standard format."""
        column_mapping = {
            # Common variations for user/employee names
            'employee': 'user',
            'employee_name': 'user',
            'name': 'user',
            'username': 'user',
            'user_name': 'user',
            
            # Common variations for date
            'date': 'date',
            'work_date': 'date',
            'timesheet_date': 'date',
            'day': 'date',
            
            # Common variations for hours
            'hours': 'hours',
            'time_spent': 'hours',
            'duration': 'hours',
            'hours_worked': 'hours',
            'time': 'hours',
            
            # Common variations for project
            'project': 'project',
            'project_name': 'project',
            'task': 'project',
            'activity': 'project',
            
            # Common variations for description
            'description': 'description',
            'notes': 'description',
            'comment': 'description',
            'details': 'description',
            'work_description': 'description'
        }
        
        # Convert column names to lowercase and strip whitespace
        df.columns = df.columns.str.lower().str.strip()
        
        # Map columns to standard names
        df = df.rename(columns=column_mapping)
        
        return df
    
    def parse_timesheet_data(self, df: pd.DataFrame) -> List[TimesheetEntry]:
        """Parse DataFrame into TimesheetEntry objects."""
        
        # Normalize column names
        df = self.normalize_column_names(df)
        
        # Validate required columns
        required_columns = ['user', 'date', 'hours']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        entries = []
        
        for _, row in df.iterrows():
            try:
                # Parse date
                if isinstance(row['date'], str):
                    date = pd.to_datetime(row['date']).to_pydatetime()
                else:
                    date = row['date'].to_pydatetime() if hasattr(row['date'], 'to_pydatetime') else row['date']
                
                # Parse hours
                hours = float(row['hours']) if pd.notna(row['hours']) else 0.0
                
                # Get optional fields
                project = row.get('project', None)
                if pd.isna(project):
                    project = None
                
                description = row.get('description', None)
                if pd.isna(description):
                    description = None
                
                entry = TimesheetEntry(
                    user=str(row['user']).strip(),
                    date=date,
                    hours=hours,
                    project=project,
                    description=description
                )
                
                entries.append(entry)
                
            except Exception as e:
                console.print(f"[yellow]Warning: Skipping invalid row: {e}[/yellow]")
                continue
        
        console.print(f"[green]Parsed {len(entries)} timesheet entries[/green]")
        return entries
    
    def load_and_parse(self, sheet_name: Optional[str] = None) -> List[TimesheetEntry]:
        """Load and parse timesheet data in one step."""
        df = self.load_timesheet(sheet_name)
        return self.parse_timesheet_data(df)
    
    def get_summary_stats(self, entries: List[TimesheetEntry]) -> Dict[str, Any]:
        """Get summary statistics for timesheet entries."""
        if not entries:
            return {}
        
        total_hours = sum(entry.hours for entry in entries)
        unique_users = len(set(entry.user for entry in entries))
        date_range = {
            'start': min(entry.date for entry in entries),
            'end': max(entry.date for entry in entries)
        }
        
        user_stats = {}
        for entry in entries:
            if entry.user not in user_stats:
                user_stats[entry.user] = {'total_hours': 0, 'entries': 0}
            user_stats[entry.user]['total_hours'] += entry.hours
            user_stats[entry.user]['entries'] += 1
        
        return {
            'total_entries': len(entries),
            'total_hours': total_hours,
            'unique_users': unique_users,
            'date_range': date_range,
            'user_stats': user_stats
        }
