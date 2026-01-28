#!/usr/bin/env python3
"""Test web server endpoints"""

import requests
import time
import subprocess
import sys
from threading import Thread

def start_server():
    """Start the web server in background"""
    subprocess.run([sys.executable, "web_app.py"], capture_output=True)

def test_endpoints():
    """Test API endpoints"""
    print("🧪 Testing Web Server Endpoints...")
    
    # Wait for server to start
    time.sleep(3)
    
    base_url = "http://localhost:5000"
    
    try:
        # Test main page
        print("📄 Testing main page...")
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ Main page: OK")
        else:
            print(f"❌ Main page: {response.status_code}")
        
        # Test projects API
        print("📊 Testing projects API...")
        response = requests.get(f"{base_url}/api/projects", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"✅ Projects API: OK ({len(data.get('projects', []))} projects)")
            else:
                print(f"❌ Projects API: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ Projects API: HTTP {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running on port 5000")
    except requests.exceptions.Timeout:
        print("❌ Request timeout. Server might be slow to respond")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    # Start server in background
    print("🚀 Starting web server...")
    server_thread = Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Test endpoints
    test_endpoints()
    
    print("\n💡 To start the web server manually:")
    print("   python web_app.py")
    print("   Then open: http://localhost:5000")
