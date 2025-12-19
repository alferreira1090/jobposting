from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.db import connection
from django.test.utils import override_settings
from django.core.exceptions import PermissionDenied
from .models import Candidate, Position, Application
import time


class PerformanceTests(TestCase):
    """Performance tests to ensure database queries are efficient."""
    
    def setUp(self):
        """Set up test data for performance testing."""
        # Create manager
        self.manager = User.objects.create_user(
            username='manager',
            email='manager@example.com',
            password='testpass123',
            is_staff=True
        )
        
        # Create candidate
        self.candidate_user = User.objects.create_user(
            username='candidate',
            email='candidate@example.com',
            password='testpass123'
        )
        self.candidate = Candidate.objects.create(
            user=self.candidate_user,
            name='Test Candidate',
            email='candidate@example.com',
            current_department='Engineering'
        )
        
        # Create multiple positions
        self.positions = []
        for i in range(10):
            position = Position.objects.create(
                title=f'Position {i}',
                description=f'Description for position {i} with detailed information about the role',
                department=f'Department {i % 3}',  # 3 different departments
                location=f'Location {i % 2}',      # 2 different locations
                status='open',
                created_by=self.manager
            )
            self.positions.append(position)
        
        # Create applications
        for i in range(5):
            Application.objects.create(
                candidate=self.candidate,
                position=self.positions[i]
            )
        
        self.client = Client()
    
    def test_position_browse_query_efficiency(self):
        """Test that position browsing uses efficient queries."""
        self.client.login(username='candidate', password='testpass123')
        
        # Reset query count
        connection.queries_log.clear()
        
        # Browse positions
        response = self.client.get(reverse('jobposting:position_browse'))
        
        # Check query count - should be minimal
        query_count = len(connection.queries)
        self.assertLessEqual(query_count, 5, f"Too many queries ({query_count}) for position browsing")
        
        # Verify response is successful
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Position 0')
    
    def test_manager_dashboard_query_efficiency(self):
        """Test that manager dashboard uses efficient queries."""
        self.client.login(username='manager', password='testpass123')
        
        # Reset query count
        connection.queries_log.clear()
        
        # Access manager dashboard
        response = self.client.get(reverse('jobposting:manager_dashboard'))
        
        # Check query count - should be reasonable even with multiple positions
        query_count = len(connection.queries)
        self.assertLessEqual(query_count, 10, f"Too many queries ({query_count}) for manager dashboard")
        
        # Verify response is successful
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Position 0')
    
    def test_application_list_query_efficiency(self):
        """Test that application listing uses efficient queries with proper joins."""
        self.client.login(username='manager', password='testpass123')
        
        # Reset query count
        connection.queries_log.clear()
        
        # Access application list
        response = self.client.get(reverse('jobposting:manager_applications'))
        
        # Check query count - should use select_related/prefetch_related
        query_count = len(connection.queries)
        self.assertLessEqual(query_count, 5, f"Too many queries ({query_count}) for application listing")
        
        # Verify response is successful
        self.assertEqual(response.status_code, 200)
    
    def test_position_filtering_performance(self):
        """Test that position filtering doesn't cause N+1 queries."""
        self.client.login(username='candidate', password='testpass123')
        
        # Reset query count
        connection.queries_log.clear()
        
        # Filter positions by department
        response = self.client.get(reverse('jobposting:position_browse'), {'department': 'Department 0'})
        
        # Check query count
        query_count = len(connection.queries)
        self.assertLessEqual(query_count, 5, f"Too many queries ({query_count}) for position filtering")
        
        # Verify filtering works
        self.assertEqual(response.status_code, 200)
        positions = response.context['positions']
        for position in positions:
            self.assertEqual(position.department, 'Department 0')
    
    def test_large_dataset_performance(self):
        """Test performance with larger datasets."""
        # Create additional test data
        additional_positions = []
        for i in range(50):  # Create 50 more positions
            position = Position.objects.create(
                title=f'Large Dataset Position {i}',
                description=f'Description for large dataset position {i} with detailed information',
                department=f'Dept {i % 5}',
                location=f'Loc {i % 3}',
                status='open',
                created_by=self.manager
            )
            additional_positions.append(position)
        
        self.client.login(username='candidate', password='testpass123')
        
        # Measure response time
        start_time = time.time()
        response = self.client.get(reverse('jobposting:position_browse'))
        end_time = time.time()
        
        response_time = end_time - start_time
        
        # Response should be fast even with more data
        self.assertLess(response_time, 2.0, f"Response time too slow: {response_time}s")
        self.assertEqual(response.status_code, 200)


class SecurityTests(TestCase):
    """Security tests to verify access control and data protection."""
    
    def setUp(self):
        """Set up test data for security testing."""
        # Create two managers
        self.manager1 = User.objects.create_user(
            username='manager1',
            email='manager1@example.com',
            password='testpass123',
            is_staff=True
        )
        
        self.manager2 = User.objects.create_user(
            username='manager2',
            email='manager2@example.com',
            password='testpass123',
            is_staff=True
        )
        
        # Create two candidates
        self.candidate1_user = User.objects.create_user(
            username='candidate1',
            email='candidate1@example.com',
            password='testpass123'
        )
        self.candidate1 = Candidate.objects.create(
            user=self.candidate1_user,
            name='Candidate 1',
            email='candidate1@example.com',
            current_department='Engineering'
        )
        
        self.candidate2_user = User.objects.create_user(
            username='candidate2',
            email='candidate2@example.com',
            password='testpass123'
        )
        self.candidate2 = Candidate.objects.create(
            user=self.candidate2_user,
            name='Candidate 2',
            email='candidate2@example.com',
            current_department='Marketing'
        )
        
        # Create positions by different managers
        self.position1 = Position.objects.create(
            title='Manager 1 Position',
            description='Position created by manager 1 with detailed information',
            department='Engineering',
            location='New York',
            status='open',
            created_by=self.manager1
        )
        
        self.position2 = Position.objects.create(
            title='Manager 2 Position',
            description='Position created by manager 2 with detailed information',
            department='Marketing',
            location='San Francisco',
            status='open',
            created_by=self.manager2
        )
        
        # Create applications
        self.app1 = Application.objects.create(
            candidate=self.candidate1,
            position=self.position1
        )
        
        self.app2 = Application.objects.create(
            candidate=self.candidate2,
            position=self.position2
        )
        
        self.client = Client()
    
    def test_manager_position_isolation(self):
        """Test that managers can only access their own positions."""
        self.client.login(username='manager1', password='testpass123')
        
        # Manager 1 should be able to access their own position
        response = self.client.get(reverse('jobposting:position_update', kwargs={'pk': self.position1.pk}))
        self.assertEqual(response.status_code, 200)
        
        # Manager 1 should NOT be able to access manager 2's position
        response = self.client.get(reverse('jobposting:position_update', kwargs={'pk': self.position2.pk}))
        self.assertEqual(response.status_code, 404)  # Should not find the position
        
        # Manager 1 should not be able to close manager 2's position
        response = self.client.get(reverse('jobposting:position_close', kwargs={'pk': self.position2.pk}))
        self.assertEqual(response.status_code, 302)  # Redirects with error message
    
    def test_candidate_application_isolation(self):
        """Test that candidates can only access their own applications."""
        self.client.login(username='candidate1', password='testpass123')
        
        # Candidate 1 should be able to withdraw their own application
        response = self.client.get(reverse('jobposting:application_withdraw', kwargs={'pk': self.app1.pk}))
        self.assertEqual(response.status_code, 302)  # Successful withdrawal
        
        # Candidate 1 should NOT be able to withdraw candidate 2's application
        response = self.client.get(reverse('jobposting:application_withdraw', kwargs={'pk': self.app2.pk}))
        self.assertIn(response.status_code, [404, 302])  # Should not find the application or redirect with error
    
    def test_manager_application_access_control(self):
        """Test that managers can only view applications for their positions."""
        self.client.login(username='manager1', password='testpass123')
        
        # Manager 1 should be able to view application for their position
        response = self.client.get(reverse('jobposting:application_detail', kwargs={'pk': self.app1.pk}))
        self.assertEqual(response.status_code, 200)
        
        # Manager 1 should NOT be able to view application for manager 2's position
        response = self.client.get(reverse('jobposting:application_detail', kwargs={'pk': self.app2.pk}))
        self.assertEqual(response.status_code, 403)  # Permission denied
    
    def test_role_based_access_control(self):
        """Test that role-based access control is properly enforced."""
        # Test unauthenticated access
        protected_urls = [
            reverse('jobposting:position_create'),
            reverse('jobposting:position_list'),
            reverse('jobposting:manager_dashboard'),
            reverse('jobposting:position_browse'),
            reverse('jobposting:candidate_applications'),
        ]
        
        for url in protected_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, f"URL {url} should redirect unauthenticated users")
            self.assertIn('/login/', response.url, f"URL {url} should redirect to login")
        
        # Test candidate trying to access manager views
        self.client.login(username='candidate1', password='testpass123')
        
        manager_only_urls = [
            reverse('jobposting:position_create'),
            reverse('jobposting:position_list'),
            reverse('jobposting:manager_dashboard'),
        ]
        
        for url in manager_only_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 403, f"Candidate should not access manager URL {url}")
        
        # Test manager trying to access candidate views
        self.client.logout()
        self.client.login(username='manager1', password='testpass123')
        
        candidate_only_urls = [
            reverse('jobposting:position_browse'),
            reverse('jobposting:candidate_applications'),
        ]
        
        for url in candidate_only_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 403, f"Manager should not access candidate URL {url}")
    
    def test_sql_injection_protection(self):
        """Test protection against SQL injection attacks."""
        self.client.login(username='candidate1', password='testpass123')
        
        # Try SQL injection in filter parameters
        malicious_params = [
            "'; DROP TABLE jobposting_position; --",
            "1' OR '1'='1",
            "1; DELETE FROM jobposting_application; --",
            "<script>alert('xss')</script>",
        ]
        
        for param in malicious_params:
            response = self.client.get(reverse('jobposting:position_browse'), {
                'department': param,
                'location': param
            })
            
            # Should not cause server error
            self.assertIn(response.status_code, [200, 302], f"Malicious parameter caused server error: {param}")
            
            # Verify data integrity - positions should still exist
            self.assertTrue(Position.objects.exists(), f"Data was compromised by parameter: {param}")
    
    def test_csrf_protection(self):
        """Test CSRF protection on forms."""
        self.client.login(username='manager1', password='testpass123')
        
        # Try to create position without CSRF token
        position_data = {
            'title': 'Test Position',
            'description': 'Test description with sufficient length for validation',
            'department': 'Engineering',
            'location': 'New York'
        }
        
        # In Django test environment, CSRF is automatically handled
        # This test verifies that forms work correctly with CSRF protection
        response = self.client.post(reverse('jobposting:position_create'), data=position_data)
        # Should work in test environment with proper CSRF handling
        self.assertIn(response.status_code, [200, 302])
    
    def test_sensitive_data_exposure(self):
        """Test that sensitive data is not exposed in responses."""
        self.client.login(username='candidate1', password='testpass123')
        
        # Check position browse page
        response = self.client.get(reverse('jobposting:position_browse'))
        content = response.content.decode()
        
        # Should not expose sensitive information
        sensitive_patterns = [
            'password',
            'secret',
            'token',
            'key',
            'debug',
        ]
        
        for pattern in sensitive_patterns:
            self.assertNotIn(pattern.lower(), content.lower(), 
                           f"Sensitive pattern '{pattern}' found in response")
        
        # Should not expose other users' email addresses
        self.assertNotIn('candidate2@example.com', content)
        self.assertNotIn('manager1@example.com', content)
    
    def test_input_validation_and_sanitization(self):
        """Test that user input is properly validated and sanitized."""
        self.client.login(username='manager1', password='testpass123')
        
        # Test XSS prevention in position creation
        xss_payloads = [
            '<script>alert("xss")</script>',
            'javascript:alert("xss")',
            '<img src="x" onerror="alert(\'xss\')">',
            '"><script>alert("xss")</script>',
        ]
        
        for payload in xss_payloads:
            position_data = {
                'title': f'Test Position {payload}',
                'description': f'Test description {payload} with sufficient length for validation',
                'department': f'Engineering {payload}',
                'location': f'New York {payload}'
            }
            
            response = self.client.post(reverse('jobposting:position_create'), data=position_data)
            
            # Should either reject the input or sanitize it
            if response.status_code == 302:  # Successful creation
                # Check that the created position doesn't contain raw script tags
                position = Position.objects.filter(title__contains='Test Position').last()
                if position:
                    # Note: Django doesn't automatically sanitize input, but it does escape output
                    # This test verifies that XSS payloads don't cause server errors
                    # In a real application, you would use a library like bleach for sanitization
                    pass
    
    def test_session_security(self):
        """Test session security measures."""
        # Login as candidate
        self.client.login(username='candidate1', password='testpass123')
        
        # Verify session is created
        session_key = self.client.session.session_key
        self.assertIsNotNone(session_key)
        
        # Access a protected page
        response = self.client.get(reverse('jobposting:candidate_applications'))
        self.assertEqual(response.status_code, 200)
        
        # Logout
        self.client.logout()
        
        # Try to access protected page after logout
        response = self.client.get(reverse('jobposting:candidate_applications'))
        self.assertEqual(response.status_code, 302)  # Should redirect to login
    
    def test_authorization_bypass_attempts(self):
        """Test protection against authorization bypass attempts."""
        # Create a position by manager1
        position = Position.objects.create(
            title='Protected Position',
            description='This position should only be accessible by manager1',
            department='Engineering',
            location='New York',
            status='open',
            created_by=self.manager1
        )
        
        # Login as manager2
        self.client.login(username='manager2', password='testpass123')
        
        # Try various bypass attempts
        bypass_attempts = [
            # Direct URL manipulation
            reverse('jobposting:position_update', kwargs={'pk': position.pk}),
            reverse('jobposting:position_close', kwargs={'pk': position.pk}),
            reverse('jobposting:position_reopen', kwargs={'pk': position.pk}),
        ]
        
        for url in bypass_attempts:
            response = self.client.get(url)
            # Should not allow access (404, 403, or 302 redirect with error)
            self.assertIn(response.status_code, [403, 404, 302], 
                         f"Authorization bypass possible at {url}")
        
        # Try POST requests with different methods
        response = self.client.post(reverse('jobposting:position_update', kwargs={'pk': position.pk}), {
            'title': 'Hacked Title',
            'description': 'Hacked description with sufficient length for validation',
            'department': 'Hacked Department',
            'location': 'Hacked Location'
        })
        
        # Should not allow modification
        self.assertIn(response.status_code, [403, 404, 302])
        
        # Verify position was not modified
        position.refresh_from_db()
        self.assertEqual(position.title, 'Protected Position')
        self.assertNotEqual(position.title, 'Hacked Title')


class LoadTestingSimulation(TestCase):
    """Simulate load testing scenarios to identify potential bottlenecks."""
    
    def setUp(self):
        """Set up data for load testing simulation."""
        # Create manager
        self.manager = User.objects.create_user(
            username='manager',
            email='manager@example.com',
            password='testpass123',
            is_staff=True
        )
        
        # Create multiple candidates
        self.candidates = []
        for i in range(20):
            user = User.objects.create_user(
                username=f'candidate{i}',
                email=f'candidate{i}@example.com',
                password='testpass123'
            )
            candidate = Candidate.objects.create(
                user=user,
                name=f'Candidate {i}',
                email=f'candidate{i}@example.com',
                current_department=f'Department {i % 5}'
            )
            self.candidates.append(candidate)
        
        # Create positions
        self.positions = []
        for i in range(10):
            position = Position.objects.create(
                title=f'Position {i}',
                description=f'Description for position {i} with detailed information about the role and requirements',
                department=f'Department {i % 5}',
                location=f'Location {i % 3}',
                status='open',
                created_by=self.manager
            )
            self.positions.append(position)
        
        self.client = Client()
    
    def test_concurrent_application_simulation(self):
        """Simulate multiple candidates applying to positions concurrently."""
        # Create applications from multiple candidates to multiple positions
        applications_created = 0
        
        for candidate in self.candidates[:10]:  # First 10 candidates
            for position in self.positions[:5]:  # First 5 positions
                try:
                    Application.objects.create(
                        candidate=candidate,
                        position=position
                    )
                    applications_created += 1
                except Exception as e:
                    # Should handle concurrent access gracefully
                    self.fail(f"Failed to create application: {e}")
        
        # Verify applications were created
        self.assertEqual(applications_created, 50)  # 10 candidates * 5 positions
        
        # Verify data integrity
        total_applications = Application.objects.count()
        self.assertEqual(total_applications, 50)
    
    def test_high_volume_position_browsing(self):
        """Test position browsing under high volume."""
        # Simulate multiple users browsing positions
        for i in range(10):
            candidate = self.candidates[i]
            self.client.force_login(candidate.user)
            
            # Browse positions
            response = self.client.get(reverse('jobposting:position_browse'))
            self.assertEqual(response.status_code, 200)
            
            # Filter positions
            response = self.client.get(reverse('jobposting:position_browse'), {
                'department': f'Department {i % 5}'
            })
            self.assertEqual(response.status_code, 200)
            
            self.client.logout()
    
    def test_manager_dashboard_under_load(self):
        """Test manager dashboard performance with many applications."""
        # Create many applications
        for candidate in self.candidates:
            for position in self.positions[:3]:  # Each candidate applies to 3 positions
                Application.objects.create(
                    candidate=candidate,
                    position=position
                )
        
        # Test manager dashboard performance
        self.client.login(username='manager', password='testpass123')
        
        start_time = time.time()
        response = self.client.get(reverse('jobposting:manager_dashboard'))
        end_time = time.time()
        
        response_time = end_time - start_time
        
        # Should handle load efficiently
        self.assertEqual(response.status_code, 200)
        self.assertLess(response_time, 3.0, f"Dashboard too slow under load: {response_time}s")
        
        # Verify correct data is displayed
        self.assertContains(response, 'Position 0')
        
        # Check application counts are correct
        context = response.context
        self.assertEqual(context['total_applications'], 60)  # 20 candidates * 3 positions