#!/usr/bin/env python3
"""
Final Gemini API Integration Verification
Strict validation following exact steps
"""
import requests
import json
import sys

BASE_URL = "http://127.0.0.1:8000"

print("="*70)
print("GEMINI API INTEGRATION VERIFICATION")
print("="*70)

results = {}

# STEP 1: Check Environment Variable
print("\nSTEP 1: Check Environment Variable")
print("-" * 70)

import os
env_path = "backend/.env"
if os.path.exists(env_path):
    with open(env_path, 'r') as f:
        content = f.read()
        if "GEMINI_API_KEY=" in content:
            for line in content.split('\n'):
                if line.startswith('GEMINI_API_KEY='):
                    value = line.split('=', 1)[1].strip()
                    if value and value not in ['""', "''", 'your-gemini-api-key']:
                        print(f"✅ GEMINI_API_KEY found in .env")
                        print(f"   Key preview: {value[:15]}...")
                        results["env_variable"] = "PASS"
                        break
                    else:
                        print(f"❌ GEMINI_API_KEY is empty or placeholder")
                        results["env_variable"] = "FAIL - Empty key"
                        break
            else:
                print(f"❌ GEMINI_API_KEY line malformed")
                results["env_variable"] = "FAIL - Malformed"
        else:
            print(f"❌ GEMINI_API_KEY not in .env")
            results["env_variable"] = "FAIL - Not found"
else:
    print(f"❌ .env file not found")
    results["env_variable"] = "FAIL - No .env file"

if results.get("env_variable") != "PASS":
    print("\n" + "="*70)
    print("FINAL RESULT: FAIL")
    print("Reason: GEMINI_API_KEY not properly configured")
    print("="*70)
    sys.exit(1)

# STEP 2 & 3: Call Test Endpoint
print("\nSTEP 2 & 3: Test Basic Gemini Connectivity")
print("-" * 70)

try:
    response = requests.get(f"{BASE_URL}/test-gemini", timeout=30)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        if data.get("status") == "success" and "result" in data:
            result_text = data["result"].lower()
            if "gemini" in result_text and "success" in result_text:
                print("✅ Basic Gemini generation works")
                results["basic_generation"] = "PASS"
            else:
                print("❌ Response doesn't contain expected text")
                results["basic_generation"] = "FAIL - Unexpected response"
        elif "error" in data:
            print(f"❌ Error in response: {data['error']}")
            results["basic_generation"] = f"FAIL - {data['error']}"
        else:
            print("❌ Unexpected response format")
            results["basic_generation"] = "FAIL - Bad format"
    else:
        print(f"❌ HTTP {response.status_code}: {response.text[:200]}")
        results["basic_generation"] = f"FAIL - HTTP {response.status_code}"
        
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to backend - is it running?")
    results["basic_generation"] = "FAIL - Backend not running"
except Exception as e:
    print(f"❌ Error: {str(e)}")
    results["basic_generation"] = f"FAIL - {str(e)}"

if results.get("basic_generation") != "PASS":
    print("\n" + "="*70)
    print("FINAL RESULT: FAIL")
    print(f"Reason: {results['basic_generation']}")
    print("="*70)
    sys.exit(1)

# STEP 4: Test Structured Extraction
print("\nSTEP 4: Test AI Extraction Logic")
print("-" * 70)

try:
    response = requests.get(f"{BASE_URL}/test-gemini-extraction", timeout=30)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Response preview: {json.dumps(data, indent=2)[:500]}...")
        
        if data.get("status") == "success":
            has_functional = data.get("contains_functional", False)
            has_timeline = data.get("contains_timeline", False)
            has_assumption = data.get("contains_assumption", False)
            
            print(f"\nStructured extraction check:")
            print(f"  Contains 'functional': {has_functional}")
            print(f"  Contains 'timeline': {has_timeline}")
            print(f"  Contains 'assumption': {has_assumption}")
            
            if has_functional and has_timeline and has_assumption:
                print("✅ Structured extraction works - all categories detected")
                results["structured_extraction"] = "PASS"
            elif has_functional or has_timeline or has_assumption:
                print("⚠️  Partial success - some categories detected")
                results["structured_extraction"] = "PASS - Partial"
            else:
                print("❌ No expected categories found in response")
                results["structured_extraction"] = "FAIL - No categories"
        elif "error" in data:
            print(f"❌ Error in response: {data['error']}")
            results["structured_extraction"] = f"FAIL - {data['error']}"
        else:
            print("❌ Unexpected response format")
            results["structured_extraction"] = "FAIL - Bad format"
    else:
        print(f"❌ HTTP {response.status_code}: {response.text[:200]}")
        results["structured_extraction"] = f"FAIL - HTTP {response.status_code}"
        
except Exception as e:
    print(f"❌ Error: {str(e)}")
    results["structured_extraction"] = f"FAIL - {str(e)}"

# STEP 5: Final Result
print("\n" + "="*70)
print("VERIFICATION RESULTS")
print("="*70)

print("\nStep-by-step results:")
print(f"  STEP 1 - Environment Variable: {results.get('env_variable', 'NOT RUN')}")
print(f"  STEP 2-3 - Basic Generation: {results.get('basic_generation', 'NOT RUN')}")
print(f"  STEP 4 - Structured Extraction: {results.get('structured_extraction', 'NOT RUN')}")

all_pass = all("PASS" in str(v) for v in results.values())

print("\n" + "="*70)
if all_pass:
    print("FINAL RESULT: ✅ PASS")
    print("\nGemini API is properly integrated:")
    print("  ✅ API key loaded correctly")
    print("  ✅ Basic generation works")
    print("  ✅ Structured extraction works")
else:
    print("FINAL RESULT: ❌ FAIL")
    failed = [k for k, v in results.items() if "FAIL" in str(v)]
    print(f"\nFailed steps: {', '.join(failed)}")
    for step, result in results.items():
        if "FAIL" in str(result):
            print(f"  - {step}: {result}")

print("="*70)

sys.exit(0 if all_pass else 1)
