# backend/fix_login.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token

def fix_login():
    print("🔧 FIXING LOGIN ISSUES...")
    
    # 1. Delete existing demo user
    User.objects.filter(username='demo').delete()
    print("✅ Deleted existing demo user")
    
    # 2. Create fresh demo user
    demo_user = User.objects.create_user(
        username='demo',
        email='demo@crm.com',
        password='demo123',
        is_active=True,
        is_staff=True,
        is_superuser=True
    )
    print("✅ Created demo user")
    print(f"   Username: {demo_user.username}")
    print(f"   Password: demo123")
    print(f"   Active: {demo_user.is_active}")
    print(f"   Password check: {demo_user.check_password('demo123')}")
    
    # 3. Create token
    Token.objects.filter(user=demo_user).delete()
    token = Token.objects.create(user=demo_user)
    print("✅ Created auth token")
    print(f"   Token: {token.key}")
    
    # 4. Test authentication
    from django.contrib.auth import authenticate
    user = authenticate(username='demo', password='demo123')
    print(f"\n🔍 TEST AUTHENTICATION:")
    print(f"   Authenticate result: {user}")
    print(f"   User is not None: {user is not None}")
    
    if user:
        print("✅ Authentication works in Django")
    else:
        print("❌ Authentication fails in Django")
        print("   This means the user/password is wrong in Django itself")
    
    return demo_user, token

if __name__ == '__main__':
    user, token = fix_login()
    
    print("\n📋 NEXT STEPS:")
    print("1. Make sure Django server is running")
    print("2. Test with curl:")
    print(f"   curl -X POST http://localhost:8000/api/auth/login/ \\")
    print("     -H 'Content-Type: application/json' \\")
    print("     -d '{\"username\": \"demo\", \"password\": \"demo123\"}'")
    print("3. Check browser console for CORS errors")