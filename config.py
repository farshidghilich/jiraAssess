import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration management for API keys and settings."""
    
    # Jira Data Center Configuration
    JIRA_URL = os.getenv('JIRA_URL')
    JIRA_PERSONAL_ACCESS_TOKEN = os.getenv('JIRA_PERSONAL_ACCESS_TOKEN')
    JIRA_USERNAME = os.getenv('JIRA_USERNAME')
    JIRA_PASSWORD = os.getenv('JIRA_PASSWORD')
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # Application Settings
    MAX_RESULTS_PER_PAGE = 100
    REQUEST_TIMEOUT = 30
    
    # Filtering Configuration
    PROJECT_KEYS = os.getenv('PROJECT_KEYS', '').split(',') if os.getenv('PROJECT_KEYS') else None
    START_DATE = os.getenv('START_DATE')  # Format: YYYY-MM-DD
    END_DATE = os.getenv('END_DATE')      # Format: YYYY-MM-DD
    
    @classmethod
    def validate(cls, require_openai=True):
        """Validate that all required configuration is present."""
        required_vars = ['JIRA_URL']
        
        # OpenAI is optional for some tools
        if require_openai:
            required_vars.append('OPENAI_API_KEY')
        
        # Check authentication method
        has_pat = bool(cls.JIRA_PERSONAL_ACCESS_TOKEN)
        has_basic_auth = bool(cls.JIRA_USERNAME and cls.JIRA_PASSWORD)
        
        if not has_pat and not has_basic_auth:
            # No authentication configured — raise a clear error message instead of
            # adding a composite string as a variable name which causes AttributeError
            raise ValueError(
                "Missing JIRA credentials: set JIRA_PERSONAL_ACCESS_TOKEN or JIRA_USERNAME and JIRA_PASSWORD"
            )
        
        # Safely check required variables (use getattr default to None)
        missing_vars = [var for var in required_vars if not getattr(cls, var, None)]
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True
    
    @classmethod
    def get_auth_method(cls):
        """Determine which authentication method to use."""
        if cls.JIRA_PERSONAL_ACCESS_TOKEN:
            return 'pat'
        elif cls.JIRA_USERNAME and cls.JIRA_PASSWORD:
            return 'basic'
        else:
            return None
    
    @classmethod
    def get_project_filter(cls):
        """Get project keys filter as a list."""
        if cls.PROJECT_KEYS:
            # Clean up the list (remove empty strings and strip whitespace)
            return [key.strip() for key in cls.PROJECT_KEYS if key.strip()]
        return None
    
    @classmethod
    def get_date_filter(cls):
        """Get date range filter."""
        start_date = None
        end_date = None
        
        if cls.START_DATE:
            try:
                from datetime import datetime
                start_date = datetime.strptime(cls.START_DATE, '%Y-%m-%d')
            except ValueError:
                raise ValueError(f"Invalid START_DATE format. Use YYYY-MM-DD, got: {cls.START_DATE}")
        
        if cls.END_DATE:
            try:
                from datetime import datetime
                end_date = datetime.strptime(cls.END_DATE, '%Y-%m-%d')
            except ValueError:
                raise ValueError(f"Invalid END_DATE format. Use YYYY-MM-DD, got: {cls.END_DATE}")
        
        return start_date, end_date
