import requests
import json

BASE_URL = "http://localhost:8000/api"

print("🧪 Testing Registration Endpoint...\n")

# Test 1: Register a new user
print("1️⃣ Testing user registration...")
user_data = {
    "email": "testuser@example.com",
    "username": "testuser",
    "password": "SecurePassword123!",
    "full_name": "Test User"
}

try:
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Registration successful!")
        print(f"   User ID: {data['user']['id']}")
        print(f"   Username: {data['user']['username']}")
        print(f"   Email: {data['user']['email']}")
        print(f"   Token: {data['access_token'][:20]}...")
    else:
        print(f"   ❌ Registration failed")
        print(f"   Error: {response.json()}")
except Exception as e:
    print(f"   ❌ Exception: {str(e)}")

# Test 2: Try to register with same email (should fail)
print("\n2️⃣ Testing duplicate email (should fail)...")
try:
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 400:
        print(f"   ✅ Correctly rejected duplicate email")
        print(f"   Error message: {response.json()['detail']}")
    else:
        print(f"   ❌ Should have rejected duplicate")
except Exception as e:
    print(f"   ❌ Exception: {str(e)}")

# Test 3: Login with the registered user
print("\n3️⃣ Testing login...")
login_data = {
    "email": "testuser@example.com",
    "password": "SecurePassword123!"
}

try:
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Login successful!")
        print(f"   Username: {data['user']['username']}")
        print(f"   Token: {data['access_token'][:20]}...")
    else:
        print(f"   ❌ Login failed")
        print(f"   Error: {response.json()}")
except Exception as e:
    print(f"   ❌ Exception: {str(e)}")

# Test 4: Test with very long password (bcrypt limit)
print("\n4️⃣ Testing long password (bcrypt 72 byte limit)...")
long_password_data = {
    "email": "longpass@example.com",
    "username": "longpassuser",
    "password": "A" * 100,  # 100 character password
    "full_name": "Long Password User"
}

try:
    response = requests.post(f"{BASE_URL}/auth/register", json=long_password_data)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print(f"   ✅ Long password handled correctly!")
        print(f"   User created: {response.json()['user']['username']}")
    else:
        print(f"   ❌ Failed to handle long password")
        print(f"   Error: {response.json()}")
except Exception as e:
    print(f"   ❌ Exception: {str(e)}")

print("\n" + "="*60)
print("✅ All tests completed!")
print("="*60)
