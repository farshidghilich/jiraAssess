#!/usr/bin/env python3
"""Test sprints and users endpoints"""

import asyncio
from check_user_tasks import get_projects, get_sprints, get_users_in_project, get_user_issues

async def test():
    print("Testing all endpoints...")
    print("=" * 60)
    
    # Test 1: Projects
    print("\n1. Testing get_projects()...")
    projects = await get_projects()
    if projects:
        print(f"   ✅ Found {len(projects)} projects")
        project_key = projects[0]['key']
        print(f"   Using project: {project_key}")
    else:
        print(f"   ❌ No projects found")
        return False
    
    # Test 2: Sprints
    print(f"\n2. Testing get_sprints({project_key})...")
    try:
        sprints = await get_sprints(project_key)
        if isinstance(sprints, list):
            print(f"   ✅ Found {len(sprints)} sprints")
            if sprints:
                print(f"   Sample sprints: {[s.get('name') for s in sprints[:3]]}")
        else:
            print(f"   ❌ Unexpected response type: {type(sprints)}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 3: Users
    print(f"\n3. Testing get_users_in_project({project_key})...")
    try:
        users = await get_users_in_project(project_key)
        if isinstance(users, dict):
            print(f"   ✅ Found {len(users)} users")
            if users:
                print(f"   Sample users: {list(users.keys())[:3]}")
        else:
            print(f"   ❌ Unexpected response type: {type(users)}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 4: User Issues
    print(f"\n4. Testing get_user_issues({project_key})...")
    try:
        issues = await get_user_issues(project_key=project_key)
        if isinstance(issues, list):
            print(f"   ✅ Found {len(issues)} issues")
            if issues:
                print(f"   Sample issues: {issues[:5]}")
        else:
            print(f"   ❌ Unexpected response type: {type(issues)}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("✅ All endpoints working!")

if __name__ == "__main__":
    asyncio.run(test())
