import requests
import json

print("=== Testing Login Endpoint ===")

# Test login endpoint
url = "http://localhost:8000/api/auth/login/"
headers = {
    "Content-Type": "application/json",
    "Origin": "http://localhost:5173"
}
data = {
    "username": "demo",
    "password": "demo123"
}

print(f"Testing URL: {url}")
print(f"With data: {json.dumps(data)}")

try:
    response = requests.post(url, json=data, headers=headers, timeout=10)
    
    print(f"\n=== RESPONSE ===")
    print(f"Status Code: {response.status_code}")
    print(f"Status: {response.reason}")
    
    print(f"\n=== HEADERS ===")
    for key, value in response.headers.items():
        print(f"{key}: {value}")
    
    print(f"\n=== BODY ===")
    if response.text:
        try:
            json_data = response.json()
            print(json.dumps(json_data, indent=2))
        except:
            print(f"Raw: {response.text}")
    else:
        print("(Empty response)")
        
except requests.exceptions.ConnectionError:
    print("ERROR: Cannot connect to server. Is Django running?")
    print("Run: python manage.py runserver")
except requests.exceptions.Timeout:
    print("ERROR: Request timeout")
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")

print("\n=== END TEST ===")
