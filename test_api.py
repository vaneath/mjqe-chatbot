#!/usr/bin/env python3
"""
Simple test script for the Knowledge Chatbot API
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"

def test_health():
    """Test the health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health")
        print(f"Health Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_llm_status():
    """Test the LLM status endpoint"""
    print("\nTesting LLM status endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/llm-status")
        print(f"LLM Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"LLM status check failed: {e}")
        return False

def test_collection_info():
    """Test the collection info endpoint"""
    print("\nTesting collection info endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/collection-info")
        print(f"Collection Info: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Collection info check failed: {e}")
        return False

def test_upload_text():
    """Test uploading text content"""
    print("\nTesting text upload...")
    try:
        sample_text = """
        Company Refund Policy
        
        Our company offers a 30-day money-back guarantee on all products.
        Customers can return any product within 30 days of purchase for a full refund.
        The product must be in its original condition and packaging.
        
        To request a refund, customers should:
        1. Contact our customer service team
        2. Provide their order number
        3. Explain the reason for the return
        4. Ship the product back to our warehouse
        
        Refunds will be processed within 5-7 business days after we receive the returned item.
        """
        
        data = {
            "text": sample_text,
            "source_name": "refund_policy_test"
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/upload-text", json=data)
        print(f"Text Upload: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Text upload failed: {e}")
        return False

def test_ask_question():
    """Test asking a question"""
    print("\nTesting question asking...")
    try:
        data = {
            "query": "What is the refund policy?",
            "top_k": 3
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/ask", json=data)
        print(f"Ask Question: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Answer: {result['answer']}")
            print(f"Processing Time: {result.get('processing_time', 'N/A')} seconds")
            print(f"Context Documents: {len(result['context_docs'])} found")
        else:
            print(f"Error Response: {json.dumps(response.json(), indent=2)}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"Question asking failed: {e}")
        return False

def test_supported_formats():
    """Test getting supported formats"""
    print("\nTesting supported formats...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/supported-formats")
        print(f"Supported Formats: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Supported formats check failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=== Knowledge Chatbot API Test Suite ===\n")
    
    tests = [
        ("Health Check", test_health),
        ("LLM Status", test_llm_status),
        ("Collection Info", test_collection_info),
        ("Supported Formats", test_supported_formats),
        ("Text Upload", test_upload_text),
        ("Ask Question", test_ask_question),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"Running: {test_name}")
        print('='*50)
        
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"Test {test_name} failed with exception: {e}")
            results.append((test_name, False))
        
        time.sleep(1)  # Small delay between tests
    
    # Summary
    print(f"\n{'='*50}")
    print("TEST SUMMARY")
    print('='*50)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "PASS" if success else "FAIL"
        print(f"{test_name}: {status}")
        if success:
            passed += 1
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")

if __name__ == "__main__":
    main() 