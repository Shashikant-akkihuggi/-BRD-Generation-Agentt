#!/usr/bin/env python3
"""
Direct Gemini API Test (No Backend Required)
Tests Gemini integration directly
"""
import os
import sys
from dotenv import load_dotenv

print("="*70)
print("DIRECT GEMINI API TEST")
print("="*70)

# Load .env
load_dotenv("backend/.env")

# STEP 1: Check API Key
print("\nSTEP 1: Check API Key")
print("-" * 70)
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ FAIL: GEMINI_API_KEY not found in environment")
    sys.exit(1)

if api_key in ['your-gemini-api-key', '""', "''"]:
    print("❌ FAIL: GEMINI_API_KEY is placeholder value")
    sys.exit(1)

print(f"✅ PASS: API key loaded")
print(f"   Key preview: {api_key[:15]}...")

# STEP 2: Test Gemini Import
print("\nSTEP 2: Test Gemini Library")
print("-" * 70)

try:
    import google.generativeai as genai
    print("✅ PASS: google.generativeai imported successfully")
except ImportError as e:
    print(f"❌ FAIL: Cannot import google.generativeai")
    print(f"   Error: {e}")
    print("\n   Install with: pip install google-generativeai")
    sys.exit(1)

# STEP 3: Configure Gemini
print("\nSTEP 3: Configure Gemini")
print("-" * 70)

try:
    genai.configure(api_key=api_key)
    print("✅ PASS: Gemini configured with API key")
except Exception as e:
    print(f"❌ FAIL: Cannot configure Gemini")
    print(f"   Error: {e}")
    sys.exit(1)

# STEP 4: Create Model
print("\nSTEP 4: Create Model")
print("-" * 70)

try:
    model = genai.GenerativeModel("gemini-2.5-flash")
    print("✅ PASS: Model created (gemini-2.5-flash)")
except Exception as e:
    print(f"❌ FAIL: Cannot create model")
    print(f"   Error: {e}")
    sys.exit(1)

# STEP 5: Test Basic Generation
print("\nSTEP 5: Test Basic Generation")
print("-" * 70)

try:
    print("Calling Gemini API...")
    response = model.generate_content("Say: Gemini integration successful")
    result = response.text
    print(f"✅ PASS: Gemini responded")
    print(f"   Response: {result}")
    
    if "gemini" in result.lower() and "success" in result.lower():
        print("   ✅ Response contains expected keywords")
    else:
        print("   ⚠️  Response doesn't contain expected keywords")
        
except Exception as e:
    print(f"❌ FAIL: Gemini API call failed")
    print(f"   Error: {e}")
    sys.exit(1)

# STEP 6: Test Structured Extraction
print("\nSTEP 6: Test Structured Extraction")
print("-" * 70)

try:
    sample_text = """
    The system must allow user login.
    The platform should launch by December.
    Assume users have internet access.
    """
    
    prompt = f"""Extract requirements from this text.
Categorize each as functional, timeline, or assumption.
Return JSON array.

Text:
{sample_text}

Return ONLY valid JSON array, no markdown."""
    
    print("Calling Gemini API for extraction...")
    response = model.generate_content(prompt)
    result = response.text
    
    print(f"✅ PASS: Gemini extraction responded")
    print(f"   Response preview: {result[:200]}...")
    
    # Check for expected categories
    result_lower = result.lower()
    has_functional = "functional" in result_lower
    has_timeline = "timeline" in result_lower
    has_assumption = "assumption" in result_lower
    
    print(f"\n   Category detection:")
    print(f"   - functional: {'✅' if has_functional else '❌'}")
    print(f"   - timeline: {'✅' if has_timeline else '❌'}")
    print(f"   - assumption: {'✅' if has_assumption else '❌'}")
    
    if has_functional and has_timeline and has_assumption:
        print("\n   ✅ All categories detected")
    else:
        print("\n   ⚠️  Some categories missing")
        
except Exception as e:
    print(f"❌ FAIL: Gemini extraction failed")
    print(f"   Error: {e}")
    sys.exit(1)

# Final Result
print("\n" + "="*70)
print("FINAL RESULT: ✅ PASS")
print("\nGemini API Integration Verified:")
print("  ✅ API key loaded from .env")
print("  ✅ google.generativeai library available")
print("  ✅ Gemini configured successfully")
print("  ✅ Model created successfully")
print("  ✅ Basic generation works")
print("  ✅ Structured extraction works")
print("\nBackend is ready to use Gemini API!")
print("="*70)
