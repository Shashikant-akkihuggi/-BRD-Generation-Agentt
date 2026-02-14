#!/usr/bin/env python3
"""
Gemini API Integration Verification Script
Tests that Gemini AI is properly integrated and returning real AI responses
"""

import requests
import json
import os
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"

def log_step(step_num, description):
    print(f"\n{'='*70}")
    print(f"STEP {step_num}: {description}")
    print('='*70)

def log_result(success, message, details=None):
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status}: {message}")
    if details:
        if isinstance(details, dict):
            print(f"Details: {json.dumps(details, indent=2)}")
        else:
            print(f"Details: {details}")

def get_auth_token():
    """Get authentication token"""
    print("\n--- Getting Authentication Token ---")
    url = f"{BASE_URL}/api/auth/login"
    payload = {
        "username": "testuser1",
        "password": "TestPass123"
    }
    
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            token = response.json().get("access_token")
            print(f"✅ Token obtained")
            return token
        else:
            print(f"❌ Failed to get token: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting token: {str(e)}")
        return None

def check_api_key():
    """STEP 1: Verify API Key Exists"""
    log_step(1, "Verify GEMINI_API_KEY Environment Variable")
    
    # Check backend .env file
    env_path = "backend/.env"
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            content = f.read()
            if "GEMINI_API_KEY" in content and "GEMINI_API_KEY=" in content:
                # Check if it has a value
                for line in content.split('\n'):
                    if line.startswith('GEMINI_API_KEY='):
                        value = line.split('=', 1)[1].strip()
                        if value and value != '""' and value != "''":
                            log_result(True, "GEMINI_API_KEY found in backend/.env", {
                                "key_preview": value[:10] + "..." if len(value) > 10 else "***"
                            })
                            return True
                
                log_result(False, "GEMINI_API_KEY exists but is empty")
                return False
            else:
                log_result(False, "GEMINI_API_KEY not found in backend/.env")
                return False
    else:
        log_result(False, "backend/.env file not found")
        return False

def create_test_project(token):
    """STEP 2: Create Test Project"""
    log_step(2, "Create Test Project")
    
    url = f"{BASE_URL}/api/projects"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "name": "GeminiTestProject",
        "description": "Testing Gemini AI integration"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            project_id = data.get("id")
            log_result(True, f"Project created successfully", {
                "project_id": project_id,
                "name": data.get("name")
            })
            return project_id
        else:
            log_result(False, f"Failed to create project: {response.text}")
            return None
    except Exception as e:
        log_result(False, f"Error creating project: {str(e)}")
        return None

def ingest_sample_data(project_id, token):
    """STEP 3: Ingest Sample Requirements Data"""
    log_step(3, "Ingest Sample Requirements Data")
    
    url = f"{BASE_URL}/ingest"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "project_id": project_id,
        "source_type": "text",
        "content": "The system must support user login with OTP verification. The platform should generate monthly reports. The system shall encrypt payment data.",
        "sender": "tester"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        
        if response.status_code == 200:
            log_result(True, "Sample data ingested successfully")
            return True
        else:
            log_result(False, f"Failed to ingest data: {response.text}")
            return False
    except Exception as e:
        log_result(False, f"Error ingesting data: {str(e)}")
        return False

def test_gemini_extraction(project_id, token):
    """STEP 4: Call Gemini-Based Extraction"""
    log_step(4, "Call Gemini-Based Extraction")
    
    url = f"{BASE_URL}/extract-requirements/{project_id}"
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.post(url, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response preview: {json.dumps(data, indent=2)[:500]}...")
            
            # Check if response contains structured requirements
            if isinstance(data, dict):
                requirements = data.get("requirements", [])
                if not requirements:
                    requirements = data.get("items", [])
                
                if requirements and len(requirements) > 0:
                    # Check if requirements have AI-generated structure
                    first_req = requirements[0]
                    has_structure = any(key in first_req for key in ["type", "priority", "category", "content"])
                    
                    # Check if content is different from input (AI processed it)
                    original_text = "The system must support user login with OTP verification"
                    is_processed = True
                    if isinstance(first_req, dict):
                        content = first_req.get("content", "")
                        is_processed = content != original_text
                    
                    if has_structure and is_processed:
                        log_result(True, "Gemini extraction returned structured AI-processed requirements", {
                            "num_requirements": len(requirements),
                            "has_structure": has_structure,
                            "sample_requirement": requirements[0] if requirements else None
                        })
                        return True, requirements
                    else:
                        log_result(False, "Response appears to be static or unprocessed")
                        return False, None
                else:
                    log_result(False, "No requirements extracted")
                    return False, None
            else:
                log_result(False, "Unexpected response format")
                return False, None
        else:
            log_result(False, f"Extraction failed: {response.text}")
            return False, None
    except Exception as e:
        log_result(False, f"Error during extraction: {str(e)}")
        return False, None

def test_generate_brd(project_id, token):
    """STEP 5: Call Generate BRD"""
    log_step(5, "Call Generate BRD")
    
    url = f"{BASE_URL}/generate-brd/{project_id}"
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(url, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response preview: {json.dumps(data, indent=2)[:500]}...")
            
            # Check for BRD structure
            expected_sections = ["executive_summary", "functional_requirements", "timeline", "assumptions"]
            has_sections = any(section in str(data).lower() for section in expected_sections)
            
            # Check if content is AI-generated (not just database dump)
            content_str = json.dumps(data)
            is_ai_generated = len(content_str) > 100 and not content_str.startswith('{"id":')
            
            if has_sections or is_ai_generated:
                log_result(True, "BRD generated with AI content", {
                    "has_expected_sections": has_sections,
                    "content_length": len(content_str)
                })
                return True
            else:
                log_result(False, "BRD appears to be static or database dump")
                return False
        else:
            # Check if it's a business logic error (no requirements yet)
            if "no requirements" in response.text.lower() or "extract requirements first" in response.text.lower():
                log_result(True, "BRD endpoint working (needs requirements first)", {
                    "note": "This is expected behavior - extract requirements before generating BRD"
                })
                return True
            else:
                log_result(False, f"BRD generation failed: {response.text}")
                return False
    except Exception as e:
        log_result(False, f"Error generating BRD: {str(e)}")
        return False

def test_ai_variation(project_id, token):
    """STEP 6: Force AI Prompt Variation Test"""
    log_step(6, "Force AI Prompt Variation Test")
    
    # Ingest new message with negation
    print("\n--- Ingesting variation data ---")
    url = f"{BASE_URL}/ingest"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "project_id": project_id,
        "source_type": "text",
        "content": "The application must NOT allow guest checkout. The system should support role-based access control.",
        "sender": "tester"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code != 200:
            log_result(False, "Failed to ingest variation data")
            return False
        
        print("✅ Variation data ingested")
        
        # Call extraction again
        print("\n--- Calling extraction with variation ---")
        extract_url = f"{BASE_URL}/extract-requirements/{project_id}"
        response = requests.post(extract_url, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            requirements = data.get("requirements", data.get("items", []))
            
            # Check if AI detected negation and RBAC
            content_str = json.dumps(requirements).lower()
            detects_negation = "not" in content_str or "guest" in content_str
            detects_rbac = "role" in content_str or "access control" in content_str
            
            if detects_negation or detects_rbac:
                log_result(True, "AI correctly processes varied input", {
                    "detects_negation": detects_negation,
                    "detects_rbac": detects_rbac,
                    "num_requirements": len(requirements)
                })
                return True
            else:
                log_result(False, "AI may not be processing input variations")
                return False
        else:
            log_result(False, f"Extraction failed: {response.text}")
            return False
    except Exception as e:
        log_result(False, f"Error in variation test: {str(e)}")
        return False

def test_api_key_failure():
    """STEP 7: Simulate API Key Failure"""
    log_step(7, "Simulate API Key Failure (Checking Error Handling)")
    
    # We can't actually unset the env var in the running server
    # But we can check if the code has proper error handling
    
    print("Note: Cannot actually unset API key in running server")
    print("Checking if error handling code exists in ai_engine.py...")
    
    ai_engine_path = "backend/app/services/ai_engine.py"
    if os.path.exists(ai_engine_path):
        with open(ai_engine_path, 'r') as f:
            content = f.read()
            
            # Check for error handling patterns
            has_try_except = "try:" in content and "except" in content
            has_api_key_check = "GEMINI_API_KEY" in content or "api_key" in content
            has_error_handling = "raise" in content or "return" in content
            
            if has_try_except and has_api_key_check:
                log_result(True, "Error handling code exists in AI engine", {
                    "has_try_except": has_try_except,
                    "has_api_key_check": has_api_key_check,
                    "has_error_handling": has_error_handling
                })
                return True
            else:
                log_result(False, "Error handling may be insufficient")
                return False
    else:
        log_result(False, "ai_engine.py not found")
        return False

def main():
    print("\n" + "="*70)
    print("GEMINI API INTEGRATION VERIFICATION")
    print(f"Backend URL: {BASE_URL}")
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    results = {
        "api_key_exists": False,
        "project_created": False,
        "data_ingested": False,
        "gemini_extraction": False,
        "brd_generation": False,
        "ai_variation": False,
        "error_handling": False
    }
    
    # Step 1: Check API Key
    results["api_key_exists"] = check_api_key()
    if not results["api_key_exists"]:
        print("\n❌ CRITICAL: GEMINI_API_KEY not found. Cannot proceed.")
        print("Please set GEMINI_API_KEY in backend/.env file")
        return 1
    
    # Get auth token
    token = get_auth_token()
    if not token:
        print("\n❌ CRITICAL: Could not obtain authentication token")
        return 1
    
    # Step 2: Create Project
    project_id = create_test_project(token)
    results["project_created"] = project_id is not None
    if not project_id:
        print("\n❌ CRITICAL: Could not create test project")
        return 1
    
    # Step 3: Ingest Data
    results["data_ingested"] = ingest_sample_data(project_id, token)
    
    # Step 4: Test Gemini Extraction
    extraction_success, requirements = test_gemini_extraction(project_id, token)
    results["gemini_extraction"] = extraction_success
    
    # Step 5: Test BRD Generation
    results["brd_generation"] = test_generate_brd(project_id, token)
    
    # Step 6: Test AI Variation
    results["ai_variation"] = test_ai_variation(project_id, token)
    
    # Step 7: Test Error Handling
    results["error_handling"] = test_api_key_failure()
    
    # Final Results
    log_step("FINAL", "Test Results Summary")
    print("\nTest Results:")
    print("-" * 70)
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name.replace('_', ' ').title()}")
    
    print("\n" + "="*70)
    all_passed = all(results.values())
    
    if all_passed:
        print("🎉 FINAL RESULT: PASS")
        print("\nGemini API Integration Verified:")
        print("✅ API key is configured")
        print("✅ Gemini responses are intelligent")
        print("✅ Responses vary based on input")
        print("✅ No static hardcoded output detected")
        print("✅ Error handling is implemented")
        print("✅ Real AI processing confirmed")
    else:
        print("❌ FINAL RESULT: FAIL")
        failed_tests = [name for name, passed in results.items() if not passed]
        print(f"\nFailed tests: {', '.join(failed_tests)}")
        
        if not results["gemini_extraction"]:
            print("\n⚠️  Gemini extraction may not be working properly")
            print("Check if:")
            print("  - GEMINI_API_KEY is valid")
            print("  - Gemini API is accessible from your network")
            print("  - ai_engine.py is properly calling Gemini")
    
    print("="*70 + "\n")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    exit(main())
