import os
import requests
import time

# Check if API key is set (for testing purposes)
if "GROQ_API_KEY" not in os.environ:
    print("⚠️  Warning: GROQ_API_KEY not set in environment variables")
    print("Please set it before running tests:")
    print("  Windows PowerShell: $env:GROQ_API_KEY='your_api_key'")
    print("  Windows Command Prompt: set GROQ_API_KEY=your_api_key")

def test_api_connection():
    """Test if the API server is running and responding"""
    try:
        # Test the docs endpoint to see if the server is running
        response = requests.get("http://127.0.0.1:8000/docs", timeout=5)
        if response.status_code == 200:
            print("✅ API server is running and accessible!")
            return True
        else:
            print(f"❌ API server responded with status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API server. Make sure it's running on http://127.0.0.1:8000")
        return False
    except Exception as e:
        print(f"❌ Error connecting to API server: {e}")
        return False

def test_ask_endpoint():
    """Test the /ask endpoint"""
    try:
        # Test question
        test_data = {"question": "Hello, how are you?"}
        response = requests.post("http://127.0.0.1:8000/ask", json=test_data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ /ask endpoint working!")
            print(f"Response: {result}")
            return True
        else:
            print(f"❌ /ask endpoint returned status {response.status_code}: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error testing /ask endpoint: {e}")
        return False

if __name__ == "__main__":
    print("Testing RAG API connection...")
    print("\n1. Testing API connection...")
    if test_api_connection():
        print("\n2. Testing /ask endpoint...")
        test_ask_endpoint()
    else:
        print("\nThe API server is not running. Please start it with:")
        print("  $env:GROQ_API_KEY='your_api_key'; python -m uvicorn app.main:app --reload")