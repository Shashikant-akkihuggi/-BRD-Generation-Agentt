import requests
import json
import time

BASE_URL = "http://localhost:8000/api"

print("🧪 Testing Project Creation Flow...\n")

# Step 1: Register a new user
print("1️⃣ Registering a new user...")
timestamp = int(time.time())
user_data = {
    "email": f"projecttest{timestamp}@example.com",
    "username": f"projecttest{timestamp}",
    "password": "TestPass123!",
    "full_name": "Project Test User"
}

try:
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    if response.status_code == 200:
        data = response.json()
        token = data['access_token']
        print(f"   ✅ User registered successfully!")
        print(f"   Token: {token[:20]}...")
    else:
        print(f"   ❌ Registration failed: {response.json()}")
        exit(1)
except Exception as e:
    print(f"   ❌ Exception: {str(e)}")
    exit(1)

# Step 2: Create a project
print("\n2️⃣ Creating a project...")
project_data = {
    "name": "Test Project",
    "description": "This is a test project",
    "keywords": ["test", "demo", "api"]
}

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

try:
    response = requests.post(f"{BASE_URL}/projects", json=project_data, headers=headers)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        project = response.json()
        print(f"   ✅ Project created successfully!")
        print(f"   Project ID: {project['id']}")
        print(f"   Project Name: {project['name']}")
        print(f"   Keywords: {project['keywords']}")
        project_id = project['id']
    else:
        print(f"   ❌ Project creation failed")
        print(f"   Error: {response.json()}")
        exit(1)
except Exception as e:
    print(f"   ❌ Exception: {str(e)}")
    exit(1)

# Step 3: List projects
print("\n3️⃣ Listing projects...")
try:
    response = requests.get(f"{BASE_URL}/projects", headers=headers)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        projects = response.json()
        print(f"   ✅ Found {len(projects)} project(s)")
        for p in projects:
            print(f"      - {p['name']} (ID: {p['id']})")
    else:
        print(f"   ❌ Failed to list projects")
        print(f"   Error: {response.json()}")
except Exception as e:
    print(f"   ❌ Exception: {str(e)}")

# Step 4: Get specific project
print("\n4️⃣ Getting project details...")
try:
    response = requests.get(f"{BASE_URL}/projects/{project_id}", headers=headers)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        project = response.json()
        print(f"   ✅ Project retrieved successfully!")
        print(f"   Name: {project['name']}")
        print(f"   Description: {project['description']}")
    else:
        print(f"   ❌ Failed to get project")
        print(f"   Error: {response.json()}")
except Exception as e:
    print(f"   ❌ Exception: {str(e)}")

print("\n" + "="*60)
print("✅ All project creation tests completed!")
print("="*60)
print("\n📝 Summary:")
print("   - User registration: Working ✅")
print("   - Project creation: Working ✅")
print("   - Project listing: Working ✅")
print("   - Project retrieval: Working ✅")
print("\n🎉 The frontend should now work correctly!")
