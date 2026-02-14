#!/usr/bin/env python3
"""
Backend Authentication Verification Script
Tests FastAPI authentication and protected endpoints
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"

def log_step(step_num, description):
    print(f"\n{'='*60}")
    print(f"STEP {step_num}: {description}")
    print('='*60)

def log_result(success, message, details=None):
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status}: {message}")
    if details:
        print(f"Details: {json.dumps(details, indent=2)}")

def test_registration():
    """STEP 1: Register Test User"""
    log_step(1, "Register Test User")
    
    url = f"{BASE_URL}/api/auth/register"
    payload = {
        "username": "testuser1",
        "email": "testuser1@example.com",
        "password": "TestPass123"
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            log_result(True, "Registration successful")
            return True
        elif response.status_code == 400:
            log_result(True, "User already exists (continuing to login)")
            return True
        else:
            log_result(False, f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        log_result(False, f"Registration failed with error: {str(e)}")
        return False

def test_login():
    """STEP 2: Login"""
    log_step(2, "Login")
    
    url = f"{BASE_URL}/api/auth/login"
    payload = {
        "username": "testuser1",
        "password": "TestPass123"
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if "access_token" in data:
                access_token = data["access_token"]
                log_result(True, "Login successful, token received", {
                    "token_preview": access_token[:20] + "...",
                    "token_type": data.get("token_type", "bearer")
                })
                return access_token
            else:
                log_result(False, "Login response missing access_token")
                return None
        else:
            log_result(False, f"Login failed with status: {response.status_code}")
            return None
    except Exception as e:
        log_result(False, f"Login failed with error: {str(e)}")
        return None

def test_protected_without_token():
    """STEP 3: Test Protected Endpoint WITHOUT Token"""
    log_step(3, "Test Protected Endpoint WITHOUT Token")
    
    url = f"{BASE_URL}/extract-requirements/1"
    
    try:
        response = requests.post(url)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code in [401, 403]:
            log_result(True, "Protected endpoint correctly blocks unauthenticated requests")
            return True
        else:
            log_result(False, f"Expected 401/403, got {response.status_code}")
            return False
    except Exception as e:
        log_result(False, f"Request failed with error: {str(e)}")
        return False

def test_protected_with_token(access_token):
    """STEP 4: Test Protected Endpoint WITH Token"""
    log_step(4, "Test Protected Endpoint WITH Token")
    
    url = f"{BASE_URL}/extract-requirements/1"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    try:
        response = requests.post(url, headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        # Success if we get 200 or any business logic response (not 401/403)
        if response.status_code not in [401, 403]:
            log_result(True, "Protected endpoint allows authenticated requests", {
                "status_code": response.status_code,
                "authenticated": True
            })
            return True
        else:
            log_result(False, f"Token authentication failed, got {response.status_code}")
            return False
    except Exception as e:
        log_result(False, f"Request failed with error: {str(e)}")
        return False

def main():
    print("\n" + "="*60)
    print("BACKEND AUTHENTICATION VERIFICATION")
    print(f"Backend URL: {BASE_URL}")
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    results = {
        "registration": False,
        "login": False,
        "token_generated": False,
        "blocks_unauthenticated": False,
        "allows_authenticated": False
    }
    
    # Step 1: Registration
    results["registration"] = test_registration()
    
    # Step 2: Login
    access_token = test_login()
    results["login"] = access_token is not None
    results["token_generated"] = access_token is not None
    
    # Step 3: Test without token
    results["blocks_unauthenticated"] = test_protected_without_token()
    
    # Step 4: Test with token
    if access_token:
        results["allows_authenticated"] = test_protected_with_token(access_token)
    else:
        print("\n⚠️  Skipping Step 4: No access token available")
    
    # Step 5: Final Results
    log_step(5, "Final Results")
    print("\nTest Results Summary:")
    print("-" * 60)
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name.replace('_', ' ').title()}")
    
    print("\n" + "="*60)
    all_passed = all(results.values())
    if all_passed:
        print("🎉 FINAL RESULT: PASS")
        print("All authentication tests passed successfully!")
    else:
        print("❌ FINAL RESULT: FAIL")
        failed_tests = [name for name, passed in results.items() if not passed]
        print(f"Failed tests: {', '.join(failed_tests)}")
    print("="*60 + "\n")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    exit(main())
