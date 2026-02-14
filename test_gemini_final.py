#!/usr/bin/env python3
"""Final Gemini Integration Test"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def get_token():
    response = requests.post(f"{BASE_URL}/api/auth/login", 
                            json={"username": "testuser1", "password": "TestPass123"})
    if response.status_code == 200:
        return response.json().get("access_token")
    return None

print("="*70)
print("GEMINI INTEGRATION FINAL TEST")
print("="*70)

# Get token
print("\n1. Getting auth token...")
token = get_token()
if not token:
    print("❌ FAIL: Cannot get auth token")
    exit(1)
print("✅ Token obtained")

headers = {"Authorization": f"Bearer {token}"}

# Check health
print("\n2. Checking health endpoint...")
health = requests.get(f"{BASE_URL}/health")
if health.status_code == 200:
    data = health.json()
    print(f"✅ Health: {data}")
    print(f"   AI Enabled: {data.get('ai_enabled', False)}")
else:
    print(f"❌ Health check failed: {health.status_code}")

# Create project
print("\n3. Creating test project...")
proj_resp = requests.post(f"{BASE_URL}/api/projects",
                         json={"name": "Gemini Final Test", "description": "Testing Gemini"},
                         headers=headers)
if proj_resp.status_code == 200:
    project_id = proj_resp.json().get("id")
    print(f"✅ Project created: ID {project_id}")
else:
    print(f"❌ Project creation failed: {proj_resp.status_code}")
    print(proj_resp.text)
    exit(1)

# Ingest data
print("\n4. Ingesting test data...")
ingest_data = {
    "project_id": project_id,
    "source_type": "text",
    "content": "The system must allow user login with OTP verification. Payment should be processed securely using encryption. The system shall not allow guest checkout. The platform should generate monthly reports automatically.",
    "sender": "tester"
}
ingest_resp = requests.post(f"{BASE_URL}/ingest", json=ingest_data, headers=headers)
if ingest_resp.status_code == 200:
    print(f"✅ Data ingested: {ingest_resp.json()}")
else:
    print(f"❌ Ingest failed: {ingest_resp.status_code}")
    print(ingest_resp.text)
    exit(1)

# Extract requirements
print("\n5. Extracting requirements with Gemini...")
extract_resp = requests.post(f"{BASE_URL}/extract-requirements/{project_id}", headers=headers)
if extract_resp.status_code == 200:
    data = extract_resp.json()
    print(f"✅ Extraction successful:")
    print(f"   Total extracted: {data.get('total_extracted', 0)}")
    print(f"   AI powered: {data.get('ai_powered', False)}")
else:
    print(f"❌ Extraction failed: {extract_resp.status_code}")
    print(extract_resp.text)
    exit(1)

# Get requirements
print("\n6. Getting extracted requirements...")
req_resp = requests.get(f"{BASE_URL}/requirements/{project_id}", headers=headers)
if req_resp.status_code == 200:
    data = req_resp.json()
    print(f"✅ Requirements retrieved: {data.get('total', 0)} items")
    if data.get('items'):
        print("\n   Sample requirements:")
        for req in data['items'][:3]:
            print(f"   - [{req['type']}] {req['content'][:60]}...")
else:
    print(f"❌ Get requirements failed: {req_resp.status_code}")

# Generate BRD
print("\n7. Generating BRD with Gemini...")
brd_resp = requests.get(f"{BASE_URL}/generate-brd/{project_id}", headers=headers)
if brd_resp.status_code == 200:
    data = brd_resp.json()
    print(f"✅ BRD generated:")
    print(f"   AI powered: {data.get('ai_powered', False)}")
    print(f"   Total requirements: {data.get('total_requirements', 0)}")
    if data.get('brd'):
        brd = data['brd']
        print(f"\n   Executive Summary: {brd.get('executive_summary', '')[:100]}...")
else:
    print(f"❌ BRD generation failed: {brd_resp.status_code}")
    print(brd_resp.text)

print("\n" + "="*70)
print("TEST COMPLETE")
print("="*70)
