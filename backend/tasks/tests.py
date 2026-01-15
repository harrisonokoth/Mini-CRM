# backend/tasks/tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from .models import Company, Contact, Deal, Task, Activity
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
import json


class ActivityModelTests(TestCase):
    """Test the Activity model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.company = Company.objects.create(
            name='Test Company',
            created_by=self.user
        )
        
        self.contact = Contact.objects.create(
            first_name='John',
            last_name='Doe',
            email='john@example.com',
            company=self.company,
            created_by=self.user
        )
    
    def test_create_activity(self):
        """Test creating a basic activity"""
        activity = Activity.objects.create(
            contact=self.contact,
            activity_type='call',
            title='Test Call',
            description='Test description',
            created_by=self.user
        )
        
        self.assertEqual(activity.contact, self.contact)
        self.assertEqual(activity.activity_type, 'call')
        self.assertEqual(activity.title, 'Test Call')
        self.assertEqual(str(activity), 'Phone Call: Test Call - John Doe')
    
    def test_activity_followup(self):
        """Test activity follow-up functionality"""
        activity = Activity.objects.create(
            contact=self.contact,
            activity_type='email',
            title='Test Email',
            requires_followup=True,
            followup_date=timezone.now().date() - timedelta(days=1),  # Yesterday
            created_by=self.user
        )
        
        self.assertTrue(activity.requires_followup)
        self.assertTrue(activity.is_overdue_followup)


class ActivityAPITests(APITestCase):
    """Test Activity API endpoints - MINIMAL TESTS"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='apiuser',
            password='apipass123'
        )
        
        # Create token for the user
        from rest_framework.authtoken.models import Token
        self.token = Token.objects.create(user=self.user)
        
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        
        self.company = Company.objects.create(
            name='API Company',
            created_by=self.user
        )
        
        self.contact = Contact.objects.create(
            first_name='API',
            last_name='User',
            email='api@example.com',
            company=self.company,
            created_by=self.user
        )
    
    def test_create_activity_success(self):
        """Test POST /api/activities/ - SUCCESS"""
        data = {
            'contact': self.contact.id,
            'activity_type': 'call',
            'title': 'New Call',
            'description': 'Call description'
        }
        
        response = self.client.post(
            '/api/activities/',
            data=json.dumps(data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'New Call')
        self.assertEqual(response.data['activity_type'], 'call')
    
    def test_create_activity_fail_no_auth(self):
        """Test POST /api/activities/ - FAIL without auth"""
        self.client.credentials()  # Remove auth
        
        data = {
            'contact': self.contact.id,
            'activity_type': 'call',
            'title': 'New Call'
        }
        
        response = self.client.post(
            '/api/activities/',
            data=json.dumps(data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_get_activity_detail(self):
        """Test GET /api/activities/{id}/"""
        # Create an activity first
        activity = Activity.objects.create(
            contact=self.contact,
            activity_type='meeting',
            title='Test Meeting',
            created_by=self.user
        )
        
        response = self.client.get(f'/api/activities/{activity.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Test Meeting')
    
    def test_update_activity(self):
        """Test PUT /api/activities/{id}/"""
        activity = Activity.objects.create(
            contact=self.contact,
            activity_type='call',
            title='Old Title',
            created_by=self.user
        )
        
        data = {
            'contact': self.contact.id,
            'activity_type': 'call',
            'title': 'Updated Title',
            'description': 'Updated description'
        }
        
        response = self.client.put(
            f'/api/activities/{activity.id}/',
            data=json.dumps(data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        activity.refresh_from_db()
        self.assertEqual(activity.title, 'Updated Title')
    
    def test_delete_activity(self):
        """Test DELETE /api/activities/{id}/"""
        activity = Activity.objects.create(
            contact=self.contact,
            activity_type='call',
            title='To Delete',
            created_by=self.user
        )
        
        response = self.client.delete(f'/api/activities/{activity.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Activity.objects.filter(id=activity.id).exists())


class DashboardTests(APITestCase):
    """Test dashboard endpoint - MINIMAL"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='dashboarduser',
            password='dashboard123'
        )
        
        from rest_framework.authtoken.models import Token
        self.token = Token.objects.create(user=self.user)
        
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
    
    def test_dashboard_stats(self):
        """Test GET /api/dashboard/stats/"""
        response = self.client.get('/api/dashboard/stats/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Just checking that it returns something
        self.assertIsNotNone(response.data)
        self.assertIsInstance(response.data, dict)


class ContactActivityTests(APITestCase):
    """Test contact activity summary - MINIMAL"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='contactuser',
            password='contactpass123'
        )
        
        from rest_framework.authtoken.models import Token
        self.token = Token.objects.create(user=self.user)
        
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        
        self.company = Company.objects.create(
            name='Contact Company',
            created_by=self.user
        )
        
        self.contact = Contact.objects.create(
            first_name='Contact',
            last_name='Test',
            email='contact@example.com',
            company=self.company,
            created_by=self.user
        )
    
    def test_contact_activity_summary(self):
        """Test GET /api/contacts/{id}/activity-summary/"""
        response = self.client.get(f'/api/contacts/{self.contact.id}/activity-summary/')
        
        # Should return 200 even if no activities
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('contact', response.data)
        self.assertIn('stats', response.data)


# Run these tests with:
# python manage.py test tasks.tests.ActivityModelTests
# python manage.py test tasks.tests.ActivityAPITests
# python manage.py test tasks.tests.DashboardTests
# python manage.py test tasks.tests.ContactActivityTests

# Overall run:
# Run all tests in the tests.py file
# python manage.py test tasks.tests
# python manage.py test