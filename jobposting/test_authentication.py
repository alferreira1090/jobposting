from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.exceptions import PermissionDenied
from .models import Candidate
from .decorators import is_manager, is_candidate, get_user_role


class AuthenticationTestCase(TestCase):
    """Test authentication and role-based access control."""
    
    def setUp(self):
        """Set up test data."""
        self.client = Client()
        
        # Create a manager user
        self.manager_user = User.objects.create_user(
            username='manager',
            password='testpass123',
            is_staff=True
        )
        
        # Create a candidate user
        self.candidate_user = User.objects.create_user(
            username='candidate',
            password='testpass123',
            is_staff=False
        )
        
        # Create candidate profile
        self.candidate = Candidate.objects.create(
            user=self.candidate_user,
            name='Test Candidate',
            email='candidate@test.com',
            current_department='Engineering'
        )
    
    def test_role_detection_functions(self):
        """Test role detection helper functions."""
        # Test manager role detection
        self.assertTrue(is_manager(self.manager_user))
        self.assertFalse(is_candidate(self.manager_user))
        self.assertEqual(get_user_role(self.manager_user), 'manager')
        
        # Test candidate role detection
        self.assertFalse(is_manager(self.candidate_user))
        self.assertTrue(is_candidate(self.candidate_user))
        self.assertEqual(get_user_role(self.candidate_user), 'candidate')
        
        # Test unauthenticated user
        anonymous_user = User()
        self.assertFalse(is_manager(anonymous_user))
        self.assertFalse(is_candidate(anonymous_user))
        self.assertIsNone(get_user_role(anonymous_user))
    
    def test_candidate_dashboard_access_control(self):
        """Test that only candidates can access candidate dashboard."""
        url = reverse('jobposting:candidate_dashboard')
        
        # Test unauthenticated access - should redirect to login
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)
        
        # Test manager access - should get 403
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)
        
        # Test candidate access - should work
        self.client.login(username='candidate', password='testpass123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
    
    def test_manager_dashboard_access_control(self):
        """Test that only managers can access manager dashboard."""
        url = reverse('jobposting:manager_dashboard')
        
        # Test unauthenticated access - should redirect to login
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)
        
        # Test candidate access - should get 403
        self.client.login(username='candidate', password='testpass123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)
        
        # Test manager access - should work
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
    
    def test_candidate_registration_redirects(self):
        """Test that registration view redirects authenticated users appropriately."""
        url = reverse('jobposting:candidate_register')
        
        # Test unauthenticated access - should show registration form
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        
        # Test manager access - should redirect to manager dashboard
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('jobposting:manager_dashboard'))
        
        # Test candidate access - should redirect to candidate dashboard
        self.client.login(username='candidate', password='testpass123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('jobposting:candidate_dashboard'))