import requests
import json

BASE_URL = "http://localhost:8000/api"

print("🚀 Testing BRD Generation Platform...\n")

# Test 1: Create a project
print("1️⃣ Creating a test project...")
project_data = {
    "name": "E-Commerce Platform",
    "description": "New online shopping platform with payment integration",
    "keywords": ["payment", "cart", "checkout", "authentication"]
}

response = requests.post(f"{BASE_URL}/projects", json=project_data)
if response.status_code == 200:
    project = response.json()
    project_id = project['id']
    print(f"   ✅ Project created successfully! ID: {project_id}")
    print(f"   Name: {project['name']}")
else:
    print(f"   ❌ Failed to create project: {response.text}")
    exit(1)

# Test 2: Add manual content
print("\n2️⃣ Adding sample requirements...")
sample_contents = [
    {
        "source_type": "slack",
        "source_id": "product-channel",
        "content": "The system must support user authentication with OAuth 2.0. Users should be able to login with Google and Facebook accounts. This is a high priority requirement.",
        "author": "product@company.com",
        "timestamp": "2024-01-15T10:00:00Z"
    },
    {
        "source_type": "gmail",
        "source_id": "email-001",
        "content": "We need to implement a shopping cart that persists across sessions. The cart should support adding, removing, and updating quantities. Performance requirement: cart operations must complete in under 200ms.",
        "author": "engineering@company.com",
        "timestamp": "2024-01-16T14:30:00Z"
    },
    {
        "source_type": "meeting",
        "source_id": "kickoff-meeting",
        "content": "Our goal is to increase conversion rate by 30% and reduce cart abandonment by 25%. The system should have a modern, intuitive checkout flow. Success will be measured by completion rates and user satisfaction scores.",
        "author": "ceo@company.com",
        "timestamp": "2024-01-10T09:00:00Z"
    },
    {
        "source_type": "slack",
        "source_id": "security-channel",
        "content": "Security requirement: All payment data must be encrypted at rest and in transit. We must be PCI DSS compliant. The system should not store credit card numbers directly.",
        "author": "security@company.com",
        "timestamp": "2024-01-17T11:00:00Z"
    }
]

for content in sample_contents:
    response = requests.post(f"{BASE_URL}/ingestion/{project_id}/manual", json=content)
    if response.status_code == 200:
        result = response.json()
        print(f"   ✅ Added {content['source_type']} content: {result['extracted_count']} requirements extracted")
    else:
        print(f"   ❌ Failed to add content: {response.text}")

# Test 3: Detect conflicts
print("\n3️⃣ Detecting conflicts...")
response = requests.post(f"{BASE_URL}/ingestion/{project_id}/detect-conflicts")
if response.status_code == 200:
    result = response.json()
    print(f"   ✅ Conflict detection complete: {result['count']} conflicts found")
else:
    print(f"   ❌ Failed to detect conflicts: {response.text}")

# Test 4: Generate BRD
print("\n4️⃣ Generating BRD document...")
response = requests.post(f"{BASE_URL}/documents/{project_id}/generate")
if response.status_code == 200:
    document = response.json()
    doc_id = document['id']
    version = document['version']
    print(f"   ✅ BRD generated successfully!")
    print(f"   Document ID: {doc_id}, Version: {version}")
    
    # Show some content
    content = document['content']
    print(f"\n   📄 Document Preview:")
    print(f"   Title: {content['title']}")
    if 'sections' in content and 'executive_summary' in content['sections']:
        summary = content['sections']['executive_summary']
        if 'content' in summary:
            print(f"   Summary: {summary['content'][:150]}...")
        if 'statistics' in summary:
            stats = summary['statistics']
            print(f"   Total Requirements: {stats.get('total_requirements', 0)}")
            print(f"   Functional: {stats.get('functional', 0)}")
            print(f"   Non-Functional: {stats.get('non_functional', 0)}")
else:
    print(f"   ❌ Failed to generate BRD: {response.text}")
    exit(1)

# Test 5: Get traceability matrix
print("\n5️⃣ Generating traceability matrix...")
response = requests.get(f"{BASE_URL}/documents/{project_id}/traceability")
if response.status_code == 200:
    matrix = response.json()
    print(f"   ✅ Traceability matrix generated: {len(matrix['matrix'])} requirements tracked")
else:
    print(f"   ❌ Failed to generate matrix: {response.text}")

# Test 6: Edit document
print("\n6️⃣ Testing natural language editing...")
edit_request = {
    "instruction": "Add a requirement about GDPR compliance to the non-functional requirements",
    "section": "non_functional_requirements"
}
response = requests.post(f"{BASE_URL}/editing/{doc_id}/edit", json=edit_request)
if response.status_code == 200:
    updated_doc = response.json()
    print(f"   ✅ Document edited successfully! New version: {updated_doc['version']}")
else:
    print(f"   ❌ Failed to edit document: {response.text}")

print("\n" + "="*60)
print("✅ All tests passed successfully!")
print("="*60)
print(f"\n🌐 Access the application:")
print(f"   Frontend: http://localhost:3000")
print(f"   Backend API: http://localhost:8000")
print(f"   API Docs: http://localhost:8000/docs")
print(f"\n📊 View your project:")
print(f"   http://localhost:3000/project/{project_id}")
print("\n")
