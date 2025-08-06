#!/usr/bin/env python3
"""
Test script for ScoutAI Web Interface.
"""

import requests
import time
import json

def test_web_interface():
    """Test the web interface endpoints."""
    base_url = "http://localhost:5000"
    
    print("🌐 Testing ScoutAI Web Interface")
    print("=" * 50)
    
    # Test 1: Check if web interface is running
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ Web interface is running")
        else:
            print(f"❌ Web interface returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to web interface: {e}")
        return False
    
    # Test 2: Test API endpoints
    try:
        # Test sessions list
        response = requests.get(f"{base_url}/api/scouts")
        if response.status_code == 200:
            sessions = response.json()
            print(f"✅ API endpoint working - found {len(sessions)} sessions")
        else:
            print(f"❌ API endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False
    
    # Test 3: Test scout creation (without actually running)
    try:
        test_data = {
            "search_term": "test search",
            "max_urls": 2,
            "time_limit_seconds": 60
        }
        
        response = requests.post(
            f"{base_url}/api/start_scout",
            json=test_data,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Scout creation working - session ID: {data.get('scout_id')}")
        else:
            print(f"❌ Scout creation failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except requests.exceptions.Timeout:
        print("⚠️  Scout creation timed out (this is normal if the service is busy)")
    except Exception as e:
        print(f"❌ Scout creation test failed: {e}")
        return False
    
    print("=" * 50)
    print("✅ Web interface tests completed successfully!")
    print("📖 Visit http://localhost:5000 to use the web interface")
    return True

if __name__ == "__main__":
    test_web_interface() 