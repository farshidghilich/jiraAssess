#!/usr/bin/env python3
"""
Simple setup checker for web app
"""

import os
from pathlib import Path


def check_env_file():
    """Check if .env file exists"""
    
    env_file = Path('.env')
    
    if not env_file.exists():
        print("ERROR: .env file not found!")
        
        # Create .env with your settings
        env_content = """# Jira Assessment Tool - Environment Configuration

# Jira Data Center Configuration
JIRA_URL=https://jira.bz91.ir/

# Authentication Method 1: Personal Access Token
JIRA_PERSONAL_ACCESS_TOKEN=MTUxMjg2MTI5MjQxOktHWMSDAZehPNrB9J19k6DN/SIH

# Optional: Adjust these settings if needed
MAX_RESULTS_PER_PAGE=100
REQUEST_TIMEOUT=30
"""
        
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(env_content)
        
        print("SUCCESS: .env file created with your Jira settings")
        return True
    
    else:
        print("SUCCESS: .env file exists")
        
        # Check content
        with open('.env', 'r', encoding='utf-8') as f:
            content = f.read()
        
        if 'JIRA_URL=' in content and 'JIRA_PERSONAL_ACCESS_TOKEN=' in content:
            print("SUCCESS: .env file is properly configured")
            return True
        else:
            print("WARNING: .env file exists but may not be properly configured")
            return False


def test_jira_connection():
    """Test connection to Jira"""
    
    print("\nTesting Jira connection...")
    
    try:
        from config import Config
        from jira_client import JiraClient
        
        # Test config
        config = Config()
        config.validate(require_openai=False)
        
        print("SUCCESS: Configuration loaded")
        
        # Test connection
        import asyncio
        
        async def test_connection():
            client = JiraClient(require_openai=False)
            projects = await client.get_all_projects()
            return projects
        
        projects = asyncio.run(test_connection())
        
        if projects:
            print(f"SUCCESS: Connected to Jira! Found {len(projects)} projects")
            for project in projects[:3]:
                print(f"  - {project.get('key', 'N/A')}: {project.get('name', 'N/A')}")
            return True
        else:
            print("ERROR: Connected but no projects found")
            return False
            
    except Exception as e:
        print(f"ERROR: Connection failed: {e}")
        return False


def check_dependencies():
    """Check if required packages are installed"""
    
    print("\nChecking dependencies...")
    
    required_packages = [
        'flask', 'flask_cors', 'httpx', 'rich', 'pydantic', 'dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'flask_cors':
                import flask_cors
            elif package == 'dotenv':
                import dotenv
            else:
                __import__(package)
            print(f"SUCCESS: {package}")
        except ImportError:
            print(f"ERROR: {package} not found")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("SUCCESS: All dependencies installed")
        return True


def main():
    """Main diagnostic function"""
    
    print("="*60)
    print("Jira Quality Checker - Web App Setup Check")
    print("="*60)
    
    # Check 1: Environment file
    env_ok = check_env_file()
    
    # Check 2: Dependencies
    deps_ok = check_dependencies()
    
    # Check 3: Jira connection (only if env is ok)
    if env_ok:
        jira_ok = test_jira_connection()
    else:
        jira_ok = False
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY:")
    print(f"  Environment file: {'OK' if env_ok else 'ERROR'}")
    print(f"  Dependencies: {'OK' if deps_ok else 'ERROR'}")
    print(f"  Jira connection: {'OK' if jira_ok else 'ERROR'}")
    
    if env_ok and deps_ok and jira_ok:
        print("\nEverything looks good! You can now run:")
        print("   python web_app.py")
        print("   or")
        print("   run_web_app.bat")
    else:
        print("\nIssues found. Please fix the above problems first.")
        
        if not deps_ok:
            print("\nTo fix dependencies:")
            print("   pip install flask flask-cors httpx rich pydantic python-dotenv")
    
    print("="*60)


if __name__ == "__main__":
    main()
