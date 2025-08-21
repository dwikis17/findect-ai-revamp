#!/usr/bin/env python3
"""
Script to populate the database with dummy attendee data using the /ai/attendees/process endpoint.
"""

import json
import requests
import time
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
ENDPOINT = f"{BASE_URL}/ai/attendees/process"

def load_dummy_data(file_path: str = "../dummy-data/attendees_sample.json") -> Dict[str, Any]:
    """Load dummy data from JSON file."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")
        print("Make sure you're running this script from the scripts/ directory.")
        return None
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in {file_path}: {e}")
        return None

def process_attendee(attendee_data: Dict[str, Any]) -> bool:
    """Process a single attendee using the API endpoint."""
    try:
        response = requests.post(ENDPOINT, json=attendee_data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Successfully processed {attendee_data['attendee']['nickname']} ({attendee_data['attendee']['attendeeId']})")
            print(f"   Record ID: {result.get('record_id', 'N/A')}")
            return True
        else:
            print(f"❌ Failed to process {attendee_data['attendee']['nickname']}: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ Connection error: Make sure your API is running on {BASE_URL}")
        return False
    except Exception as e:
        print(f"❌ Error processing {attendee_data['attendee']['nickname']}: {e}")
        return False

def main():
    """Main function to populate the database."""
    print("🚀 Starting attendee database population...")
    print(f"📡 API Endpoint: {ENDPOINT}")
    print()
    
    # Load dummy data
    data = load_dummy_data()
    if not data:
        return
    
    attendees = data.get('attendees', [])
    if not attendees:
        print("❌ No attendees found in the data file.")
        return
    
    print(f"📊 Found {len(attendees)} attendees to process")
    print()
    
    # Process each attendee
    successful = 0
    failed = 0
    
    for i, attendee_data in enumerate(attendees, 1):
        print(f"Processing {i}/{len(attendees)}: {attendee_data['attendee']['nickname']}")
        
        if process_attendee(attendee_data):
            successful += 1
        else:
            failed += 1
        
        # Small delay to avoid overwhelming the API
        if i < len(attendees):
            time.sleep(0.5)
        
        print()
    
    # Summary
    print("=" * 50)
    print("📈 POPULATION SUMMARY")
    print("=" * 50)
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total: {len(attendees)}")
    
    if successful > 0:
        print(f"\n🎉 Successfully populated database with {successful} attendees!")
        print("You can now test the /ai/attendees/recommendations endpoint.")
    
    if failed > 0:
        print(f"\n⚠️  {failed} attendees failed to process. Check the errors above.")

if __name__ == "__main__":
    main()
