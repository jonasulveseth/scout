#!/usr/bin/env python3
"""
Simple test script for ScoutAI service.
This script tests the basic functionality without requiring Brain API.
"""

import requests
import json
import time
from typing import Dict, Any

class ScoutAITester:
    """Test class for ScoutAI service."""
    
    def __init__(self, base_url: str = "http://localhost:8003"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def test_health(self) -> bool:
        """Test the health endpoint."""
        try:
            response = self.session.get(f"{self.base_url}/health")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Health check passed: {data}")
                return True
            else:
                print(f"❌ Health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Health check error: {e}")
            return False
    
    def test_root(self) -> bool:
        """Test the root endpoint."""
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Root endpoint: {data}")
                return True
            else:
                print(f"❌ Root endpoint failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Root endpoint error: {e}")
            return False
    
    def test_create_scout(self, search_term: str = "Python programming") -> str:
        """Test creating a scout session."""
        try:
            payload = {
                "search_term": search_term,
                "max_urls": 3,
                "time_limit_seconds": 60
            }
            
            response = self.session.post(
                f"{self.base_url}/scout",
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                scout_id = data.get("scout_id")
                print(f"✅ Created scout session: {scout_id}")
                return scout_id
            else:
                print(f"❌ Failed to create scout: {response.status_code}")
                print(f"Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Create scout error: {e}")
            return None
    
    def test_get_scout(self, scout_id: str) -> bool:
        """Test getting scout session details."""
        try:
            response = self.session.get(f"{self.base_url}/scout/{scout_id}")
            if response.status_code == 200:
                data = response.json()
                status = data.get("status")
                print(f"✅ Scout session {scout_id}: {status}")
                return True
            else:
                print(f"❌ Failed to get scout {scout_id}: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Get scout error: {e}")
            return False
    
    def test_get_urls(self, scout_id: str) -> bool:
        """Test getting URLs for a scout session."""
        try:
            response = self.session.get(f"{self.base_url}/scout/{scout_id}/urls")
            if response.status_code == 200:
                data = response.json()
                urls = data.get("urls", [])
                print(f"✅ Scout {scout_id} URLs: {len(urls)} found")
                return True
            else:
                print(f"❌ Failed to get URLs for {scout_id}: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Get URLs error: {e}")
            return False
    
    def test_list_scouts(self) -> bool:
        """Test listing all scout sessions."""
        try:
            response = self.session.get(f"{self.base_url}/scouts")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Found {len(data)} scout sessions")
                return True
            else:
                print(f"❌ Failed to list scouts: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ List scouts error: {e}")
            return False
    
    def test_brain_health(self) -> bool:
        """Test Brain API health."""
        try:
            response = self.session.get(f"{self.base_url}/brain/health")
            if response.status_code == 200:
                data = response.json()
                healthy = data.get("healthy", False)
                status = "✅" if healthy else "❌"
                print(f"{status} Brain API health: {healthy}")
                return healthy
            else:
                print(f"❌ Brain health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Brain health error: {e}")
            return False
    
    def run_full_test(self):
        """Run a complete test suite."""
        print("🚀 Starting ScoutAI Test Suite")
        print("=" * 50)
        
        # Test basic endpoints
        if not self.test_root():
            print("❌ Root endpoint test failed")
            return False
        
        if not self.test_health():
            print("❌ Health check failed")
            return False
        
        # Test Brain API (optional)
        brain_healthy = self.test_brain_health()
        if not brain_healthy:
            print("⚠️  Brain API not available - some features may not work")
        
        # Test scout creation
        scout_id = self.test_create_scout("test search term")
        if not scout_id:
            print("❌ Scout creation failed")
            return False
        
        # Wait a bit for processing
        print("⏳ Waiting for scout processing...")
        time.sleep(5)
        
        # Test getting scout details
        if not self.test_get_scout(scout_id):
            print("❌ Get scout details failed")
            return False
        
        # Test getting URLs
        if not self.test_get_urls(scout_id):
            print("❌ Get URLs failed")
            return False
        
        # Test listing scouts
        if not self.test_list_scouts():
            print("❌ List scouts failed")
            return False
        
        print("=" * 50)
        print("✅ All tests completed successfully!")
        return True

def main():
    """Main test function."""
    tester = ScoutAITester()
    
    try:
        success = tester.run_full_test()
        if success:
            print("\n🎉 ScoutAI service is working correctly!")
        else:
            print("\n❌ Some tests failed. Check the service logs.")
    except KeyboardInterrupt:
        print("\n⏹️  Test interrupted by user")
    except Exception as e:
        print(f"\n💥 Test error: {e}")

if __name__ == "__main__":
    main() 