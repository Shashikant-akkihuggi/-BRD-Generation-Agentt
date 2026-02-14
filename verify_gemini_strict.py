#!/usr/bin/env python3
"""Strict Gemini API Integration Verification"""
import requests
import os
import sys

BASE_URL = "http://127.0.0.1:8000"
results = {}

# STEP 1: Verify Environment Variable
print("STEP 1: Verify Environment Variable")
env_path = "backend/.env"
if not os.path.exists(env_path):
    results["Gemini API Key Loaded"] = "FAIL - .env file not found"
else:
    with open(env_path, 'r') as f:
        content = f.read()
        if "GEMINI_API_KEY=" in content:
            for line in content.split('\n'):
                if line.startswith('GEMINI_API_KEY='):
                    value = line.split('=', 1)[1].strip()
                    if value and value not in ['""', "''", 'your-gemini-api-key']:
                        results["Gemini API Key Loaded"] = "PASS"
                        break
                    else:
                        results["Gemini API Key Loaded"] = "FAIL - Key is empty or placeholder"
                        break
            else:
                results["Gemini API Key Loaded"] = "FAIL - Key line malformed"
        else:
            results["Gemini API Key Loaded"] = "FAIL - GEMINI_API_KEY not in .env"

# STEP 2: Verify Backend Has Gemini Integration Code
print("STEP 2: Verify Backend Has Gemini Integration Code")
ai_engine_path = "backend/app/services/ai_engine.py"
if os.path.exists(ai_engine_path):
    with open(ai_engine_path, 'r') as f:
        code = f.read()
        has_gemini_import = "google.generativeai" in code or "import genai" in code
        has_openai_import = "import openai" in code
        has_gemini_configure = "genai.configure" in code
        has_api_key_env = "GEMINI_API_KEY" in code or "getenv" in code
        
        if has_gemini_import and has_gemini_configure:
            results["Gemini Configuration Valid"] = "PASS"
        elif has_openai_import and not has_gemini_import:
            results["Gemini Configuration Valid"] = "FAIL - Uses OpenAI, not Gemini"
        else:
            results["Gemini Configuration Valid"] = "FAIL - Gemini code not found"
else:
    results["Gemini Configuration Valid"] = "FAIL - ai_engine.py not found"

# Get auth token
def get_token():
    try:
        response = requests.post(f"{BASE_URL}/api/auth/login", 
                                json={"username": "testuser1", "password": "TestPass123"})
        if response.status_code == 200:
            return response.json().get("access_token")
    except:
        pass
    return None

token = get_token()
if not token:
    results["Gemini Endpoint Working"] = "FAIL - Cannot get auth token"
    results["Extraction Working"] = "FAIL - Cannot get auth token"
    results["AI Output Valid"] = "FAIL - Cannot get auth token"
else:
    headers = {"Authorization": f"Bearer {token}"}
    
    # STEP 3: Test Gemini Endpoint Directly
    print("STEP 3: Test Gemini Endpoint")
    try:
        # Create project
        proj_resp = requests.post(f"{BASE_URL}/api/projects", 
                                 json={"name": "GeminiVerify", "description": "Test"}, 
                                 headers=headers)
        if proj_resp.status_code == 200:
            project_id = proj_resp.json().get("id")
            
            # STEP 4: Simulate Real Extraction
            print("STEP 4: Simulate Real Extraction")
            ingest_resp = requests.post(f"{BASE_URL}/ingest",
                                       json={
                                           "project_id": project_id,
                                           "source_type": "text",
                                           "content": "The system must allow user login. Payment should be processed securely. The system shall not allow guest checkout.",
                                           "sender": "tester"
                                       },
                                       headers=headers)
            
            if ingest_resp.status_code == 200:
                # Extract
                extract_resp = requests.post(f"{BASE_URL}/extract-requirements/{project_id}",
                                            headers=headers)
                
                if extract_resp.status_code == 200:
                    results["Gemini Endpoint Working"] = "PASS"
                    results["Extraction Working"] = "PASS"
                    
                    # STEP 5: Validate AI Output Quality
                    print("STEP 5: Validate AI Output Quality")
                    data = extract_resp.json()
                    reqs = data.get("requirements", data.get("items", []))
                    
                    if len(reqs) > 0:
                        has_structure = any(k in str(reqs[0]) for k in ["type", "priority", "category", "content"])
                        is_not_empty = len(str(reqs)) > 50
                        
                        if has_structure and is_not_empty:
                            results["AI Output Valid"] = "PASS"
                        else:
                            results["AI Output Valid"] = "FAIL - Output lacks structure or is empty"
                    else:
                        results["AI Output Valid"] = "FAIL - No requirements extracted"
                elif extract_resp.status_code == 500:
                    error_msg = extract_resp.text[:200]
                    results["Gemini Endpoint Working"] = f"FAIL - 500 error: {error_msg}"
                    results["Extraction Working"] = "FAIL - Endpoint returned 500"
                    results["AI Output Valid"] = "FAIL - Endpoint failed"
                else:
                    results["Gemini Endpoint Working"] = f"FAIL - Status {extract_resp.status_code}"
                    results["Extraction Working"] = "FAIL - Unexpected status"
                    results["AI Output Valid"] = "FAIL - Endpoint failed"
            else:
                results["Gemini Endpoint Working"] = "FAIL - Cannot ingest data"
                results["Extraction Working"] = "FAIL - Cannot ingest data"
                results["AI Output Valid"] = "FAIL - Cannot ingest data"
        else:
            results["Gemini Endpoint Working"] = "FAIL - Cannot create project"
            results["Extraction Working"] = "FAIL - Cannot create project"
            results["AI Output Valid"] = "FAIL - Cannot create project"
    except Exception as e:
        results["Gemini Endpoint Working"] = f"FAIL - Exception: {str(e)[:100]}"
        results["Extraction Working"] = "FAIL - Exception occurred"
        results["AI Output Valid"] = "FAIL - Exception occurred"

# Output
print("\n" + "="*60)
print("GEMINI API VERIFICATION RESULTS")
print("="*60)
for key, value in results.items():
    print(f"{key}: {value}")

print("\n" + "="*60)
all_pass = all("PASS" in str(v) for v in results.values())
print(f"Final Verdict: {'PASS' if all_pass else 'FAIL'}")
print("="*60)

sys.exit(0 if all_pass else 1)
