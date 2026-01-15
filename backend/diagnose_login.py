# backend/diagnose_login.py
import os
import django
import requests
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

def diagnose_login():
    print("=" * 60)
    print("LOGIN DIAGNOSTIC TOOL")
    print("=" * 60)
    
    # 1. Check Django server
    print("\n1. 🔍 CHECKING DJANGO SERVER...")
    try:
        response = requests.get('http://localhost:8000/', timeout=5)
        print(f"   ✅ Django is running (Status: {response.status_code})")
    except:
        print("   ❌ Django server NOT running or unreachable")
        print("   Run: python manage.py runserver")
        return
    
    # 2. Check API endpoint
    print("\n2. 🔍 CHECKING API ENDPOINT...")
    try:
        response = requests.get('http://localhost:8000/api/', timeout=5)
        print(f"   ✅ API endpoint accessible (Status: {response.status_code})")
    except:
        print("   ❌ API endpoint not accessible")
        print("   Check urls.py configuration")
    
    # 3. Check login endpoint
    print("\n3. 🔍 CHECKING LOGIN ENDPOINT...")
    try:
        response = requests.options('http://localhost:8000/api/auth/login/', timeout=5)
        print(f"   ✅ Login endpoint exists (Status: {response.status_code})")
        print(f"   Allowed methods: {response.headers.get('allow', 'Unknown')}")
    except Exception as e:
        print(f"   ❌ Login endpoint error: {e}")
    
    # 4. Test login with demo credentials
    print("\n4. 🔍 TESTING LOGIN WITH DEMO CREDENTIALS...")
    try:
        response = requests.post(
            'http://localhost:8000/api/auth/login/',
            json={'username': 'demo', 'password': 'demo123'},
            timeout=10
        )
        
        print(f"   Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ LOGIN SUCCESSFUL!")
            print(f"   Token: {data.get('token', 'NO TOKEN!')}")
            print(f"   User: {json.dumps(data.get('user', {}), indent=2)}")
        elif response.status_code == 401:
            print(f"   ❌ LOGIN FAILED: Invalid credentials")
            print(f"   Response: {response.text}")
        elif response.status_code == 404:
            print(f"   ❌ ENDPOINT NOT FOUND: Check URL configuration")
            print(f"   Make sure 'auth/login/' is in urls.py")
        else:
            print(f"   ❌ UNEXPECTED STATUS: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   ❌ EXCEPTION: {e}")
    
    # 5. Check CORS headers
    print("\n5. 🔍 CHECKING CORS HEADERS...")
    try:
        response = requests.options('http://localhost:8000/api/auth/login/', timeout=5)
        cors_headers = {
            'Access-Control-Allow-Origin': response.headers.get('Access-Control-Allow-Origin'),
            'Access-Control-Allow-Methods': response.headers.get('Access-Control-Allow-Methods'),
            'Access-Control-Allow-Headers': response.headers.get('Access-Control-Allow-Headers'),
        }
        print(f"   CORS Headers: {json.dumps(cors_headers, indent=2)}")
        
        if cors_headers['Access-Control-Allow-Origin'] == '*':
            print("   ✅ CORS configured (allowing all origins)")
        elif 'localhost:5173' in str(cors_headers['Access-Control-Allow-Origin']):
            print("   ✅ CORS configured for frontend")
        else:
            print("   ⚠️  Check CORS settings in settings.py")
            
    except Exception as e:
        print(f"   ❌ CORS check failed: {e}")
    
    # 6. Check user in database
    print("\n6. 🔍 CHECKING DEMO USER IN DATABASE...")
    from django.contrib.auth.models import User
    from rest_framework.authtoken.models import Token
    
    try:
        user = User.objects.get(username='demo')
        print(f"   ✅ User exists: {user.username}")
        print(f"   Email: {user.email}")
        print(f"   Is active: {user.is_active}")
        print(f"   Password check: {user.check_password('demo123')}")
        
        # Check token
        try:
            token = Token.objects.get(user=user)
            print(f"   ✅ Token exists: {token.key[:20]}...")
        except Token.DoesNotExist:
            print("   ❌ No token for user!")
            print("   Creating token...")
            token = Token.objects.create(user=user)
            print(f"   ✅ New token: {token.key}")
            
    except User.DoesNotExist:
        print("   ❌ User 'demo' does not exist!")
        print("   Create with: python manage.py createsuperuser")
    
    print("\n" + "=" * 60)
    print("DIAGNOSIS COMPLETE")
    print("=" * 60)

if __name__ == '__main__':
    diagnose_login()