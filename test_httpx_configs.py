#!/usr/bin/env python3
"""
Test different httpx configurations to find one that works
"""

import asyncio
import httpx
from config import Config

async def test_configurations():
    config = Config()
    url = f"{config.JIRA_URL}/rest/api/2/myself"
    auth = (config.JIRA_USERNAME, config.JIRA_PASSWORD)
    
    configs = [
        {"verify": False, "http2": False, "mounts": None},
        {"verify": False, "http2": False, "limits": httpx.Limits(max_connections=5, max_keepalive_connections=2)},
        {"verify": False, "http2": False, "follow_redirects": False},
        {"verify": False, "http2": False, "timeout": httpx.Timeout(30.0, connect=10.0)},
    ]
    
    for i, client_config in enumerate(configs):
        print(f"\nConfig {i+1}: {list(client_config.keys())}")
        try:
            async with httpx.AsyncClient(**client_config) as client:
                response = await client.get(url, auth=auth)
                print(f"  ✅ Status: {response.status_code}")
                if response.status_code == 200:
                    data = response.json()
                    print(f"  ✅ SUCCESS! User: {data.get('displayName')}")
                    print(f"  Working config: {client_config}")
                    return client_config
        except Exception as e:
            print(f"  ❌ {type(e).__name__}: {str(e)[:100]}")
    
    print("\n❌ None of the configurations worked")
    return None

if __name__ == "__main__":
    result = asyncio.run(test_configurations())
    if result:
        print(f"\n✅ Found working configuration!")
    else:
        print(f"\n⚠️ Consider switching to requests library instead of httpx")
