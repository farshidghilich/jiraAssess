#!/usr/bin/env python3
"""
Test the fixed web app
"""

import requests
import time
import subprocess
import sys
from threading import Thread


def start_web_app():
    """Start web app in background"""
    try:
        subprocess.run([sys.executable, "web_app.py"], check=True)
    except:
        pass


def test_api():
    """Test API endpoints"""
    
    print("Starting web app...")
    
    # Start web app in background thread
    web_thread = Thread(target=start_web_app, daemon=True)
    web_thread.start()
    
    # Wait for startup
    time.sleep(5)
    
    base_url = "http://localhost:5000"
    
    print(f"Testing API at {base_url}")
    
    # Test 1: Projects
    print("\n1. Testing /api/projects")
    try:
        response = requests.get(f"{base_url}/api/projects", timeout=10)
        print(f"Status: {response.status_code}")
        data = response.json()
        if data.get('success'):
            print(f"SUCCESS: Found {len(data.get('projects', []))} projects")
            for project in data.get('projects', [])[:3]:
                print(f"  - {project.get('key')}: {project.get('name')}")
        else:
            print(f"ERROR: {data.get('error')}")
            if 'traceback' in data:
                print("Traceback:")
                print(data['traceback'])
    except Exception as e:
        print(f"ERROR: {e}")
    
    # Test 2: Sprints for DS project
    print("\n2. Testing /api/sprints/DS")
    try:
        response = requests.get(f"{base_url}/api/sprints/DS", timeout=10)
        print(f"Status: {response.status_code}")
        data = response.json()
        if data.get('success'):
            sprints = data.get('sprints', [])
            print(f"SUCCESS: Found {len(sprints)} sprints")
            for sprint in sprints[:3]:
                print(f"  - {sprint.get('name')} ({sprint.get('state')})")
        else:
            print(f"ERROR: {data.get('error')}")
            if 'traceback' in data:
                print("Traceback:")
                print(data['traceback'])
    except Exception as e:
        print(f"ERROR: {e}")
    
    # Test 3: Users for DS project
    print("\n3. Testing /api/users/DS")
    try:
        response = requests.get(f"{base_url}/api/users/DS", timeout=10)
        print(f"Status: {response.status_code}")
        data = response.json()
        if data.get('success'):
            users = data.get('users', [])
            print(f"SUCCESS: Found {len(users)} users")
            for user in users[:3]:
                print(f"  - {user.get('name')}")
        else:
            print(f"ERROR: {data.get('error')}")
            if 'traceback' in data:
                print("Traceback:")
                print(data['traceback'])
    except Exception as e:
        print(f"ERROR: {e}")
    
    print("\n" + "="*60)
    print("Test completed!")
    print("If all tests passed, you can now use:")
    print("  python web_app.py")
    print("  or")
    print("  run_web_app.bat")
    print("="*60)


if __name__ == "__main__":
    test_api()
