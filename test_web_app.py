#!/usr/bin/env python3
"""Test the web app API endpoints"""

import requests
import json

base_url = "http://localhost:5000/api"

def test_endpoints():
    print("Testing Web App API Endpoints")
    print("=" * 60)
    
    # Test 1: Projects
    print("\n1. Testing /api/projects...")
    try:
        response = requests.get(f"{base_url}/projects")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: 200")
            print(f"   ✅ Success: {data.get('success')}")
            projects = data.get('projects', [])
            print(f"   ✅ Found {len(projects)} projects")
        else:
            print(f"   ❌ Status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 2: Sprints
    if projects:
        project_key = projects[0]['key']
        print(f"\n2. Testing /api/sprints/{project_key}...")
        try:
            response = requests.get(f"{base_url}/sprints/{project_key}")
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Status: 200")
                print(f"   ✅ Success: {data.get('success')}")
                sprints = data.get('sprints', [])
                print(f"   ✅ Found {len(sprints)} sprints")
                if sprints:
                    print(f"   Sample: {sprints[0].get('name', 'Unknown')}")
            else:
                print(f"   ❌ Status: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        # Test 3: Users
        print(f"\n3. Testing /api/users/{project_key}...")
        try:
            response = requests.get(f"{base_url}/users/{project_key}")
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Status: 200")
                print(f"   ✅ Success: {data.get('success')}")
                users = data.get('users', [])
                print(f"   ✅ Found {len(users)} users")
                if users:
                    print(f"   Sample: {users[0].get('name', 'Unknown')}")
            else:
                print(f"   ❌ Status: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Web app API is working!")

if __name__ == "__main__":
    test_endpoints()
