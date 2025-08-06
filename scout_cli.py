#!/usr/bin/env python3
"""
ScoutAI Command Line Interface
Simple tool to start scout sessions from the command line.
"""

import requests
import json
import time
import sys
from datetime import datetime

class ScoutCLI:
    """Command line interface for ScoutAI."""
    
    def __init__(self, base_url="http://192.168.68.145:8003"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def start_search(self, search_term, max_urls=10, time_limit=300):
        """Start a new scout session."""
        try:
            payload = {
                "search_term": search_term,
                "max_urls": max_urls,
                "time_limit_seconds": time_limit
            }
            
            print(f"🔍 Starting scout session for: '{search_term}'")
            print(f"📊 Max URLs: {max_urls}, Time limit: {time_limit}s")
            print("⏳ Please wait...")
            
            response = self.session.post(
                f"{self.base_url}/scout",
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                scout_id = data.get("scout_id")
                print(f"✅ Session created: {scout_id}")
                return scout_id
            else:
                print(f"❌ Failed to create session: {response.status_code}")
                print(f"Response: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    
    def check_status(self, scout_id):
        """Check the status of a scout session."""
        try:
            response = self.session.get(f"{self.base_url}/scout/{scout_id}")
            if response.status_code == 200:
                data = response.json()
                status = data.get("status")
                urls_count = len(data.get("visited_urls", []))
                return status, urls_count
            else:
                return "error", 0
        except Exception:
            return "error", 0
    
    def get_summary(self, scout_id):
        """Get summary for a completed session."""
        try:
            response = self.session.get(f"{self.base_url}/scout/{scout_id}/summary")
            if response.status_code == 200:
                return response.json()
            else:
                return None
        except Exception:
            return None
    
    def monitor_session(self, scout_id, max_wait=600):
        """Monitor a scout session until completion."""
        print(f"📊 Monitoring session: {scout_id}")
        print("⏳ Waiting for completion...")
        
        start_time = time.time()
        last_status = None
        
        while time.time() - start_time < max_wait:
            status, urls_count = self.check_status(scout_id)
            
            if status != last_status:
                timestamp = datetime.now().strftime("%H:%M:%S")
                print(f"[{timestamp}] Status: {status}, URLs: {urls_count}")
                last_status = status
            
            if status in ["completed", "failed", "stopped"]:
                break
            
            time.sleep(5)
        
        if status == "completed":
            print("✅ Session completed successfully!")
            summary = self.get_summary(scout_id)
            if summary:
                print("\n📋 Summary:")
                print(f"   {summary.get('summary', 'No summary available')}")
                print(f"\n📚 Sources: {len(summary.get('sources', []))} URLs")
            else:
                print("⚠️  No summary available (Brain API may not be running)")
        else:
            print(f"❌ Session ended with status: {status}")
        
        return status

def main():
    """Main CLI function."""
    if len(sys.argv) < 2:
        print("🔍 ScoutAI Command Line Interface")
        print("")
        print("Usage:")
        print("  python3 scout_cli.py 'search term' [max_urls] [time_limit]")
        print("")
        print("Examples:")
        print("  python3 scout_cli.py 'företaget XYZ'")
        print("  python3 scout_cli.py 'Python programming' 5 180")
        print("")
        print("Or use the web interface: http://192.168.68.145:5000")
        return
    
    search_term = sys.argv[1]
    max_urls = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    time_limit = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    
    cli = ScoutCLI()
    
    # Start the search
    scout_id = cli.start_search(search_term, max_urls, time_limit)
    
    if scout_id:
        # Monitor the session
        cli.monitor_session(scout_id, time_limit + 60)
    else:
        print("❌ Failed to start scout session")

if __name__ == "__main__":
    main() 