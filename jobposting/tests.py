from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.core.exceptions import ValidationError
from django.urls import reverse
from hypothesis import given, strategies as st
from hypothesis.extra.django import TestCase as HypothesisTestCase
from .models import Candidate, Position, Application
import re


class CandidatePropertyTests(HypothesisTestCase):
    """Property-based tests for Candidate model validation and constraints."""
    
    @given(
        name=st.text(min_size=1, max_size=200).filter(lambda x: x.strip()),
        email=st.emails(),
        department=st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
        username=st.text(min_size=1, max_size=150).filter(lambda x: x.strip())
    )
    def test_property_6_candidate_registration_validation(self, name, email, department, username):
        """
        Property 6: Candidate Registration Validation
        For any candidate registration attempt, the system should require name, email, 
        and current department, and validate email format.
        **Feature: internal-job-posting, Property 6: Candidate Registration Validation**
        **Validates: Requirements 2.1, 2.2**
        """
        # Create a user first
        user = User.objects.create_user(username=username, email=email)
        
        # Create candidate with all required fields
        candidate = Candidate(
            user=user,
            name=name,
            email=email,
            current_department=department
        )
        
        # Should validate successfully with all required fields
        candidate.full_clean()  # This validates the model
        candidate.save()
        
        # Verify the candidate was created with correct data
        saved_candidate = Candidate.objects.get(id=candidate.id)
        self.assertEqual(saved_candidate.name, name)
        self.assertEqual(saved_candidate.email, email)
        self.assertEqual(saved_candidate.current_department, department)
        self.assertEqual(saved_candidate.user, user)
    
    def test_property_6_missing_required_fields(self):
        """
        Test that missing required fields cause validation errors.
        **Feature: internal-job-posting, Property 6: Candidate Registration Validation**
        **Validates: Requirements 2.1**
        """
        user = User.objects.create_user(username="testuser", email="test@example.com")
        
        # Test missing name
        with self.assertRaises(ValidationError):
            candidate = Candidate(
                user=user,
                name="",  # Empty name should fail
                email="test@example.com",
                current_department="Engineering"
            )
            candidate.full_clean()
        
        # Test missing email
        with self.assertRaises(ValidationError):
            candidate = Candidate(
                user=user,
                name="Test User",
                email="",  # Empty email should fail
                current_department="Engineering"
            )
            candidate.full_clean()
        
        # Test missing department
        with self.assertRaises(ValidationError):
            candidate = Candidate(
                user=user,
                name="Test User",
                email="test@example.com",
                current_department=""  # Empty department should fail
            )
            candidate.full_clean()
    
    @given(
        email1=st.emails(),
        email2=st.emails(),
        name1=st.text(min_size=1, max_size=200).filter(lambda x: x.strip()),
        name2=st.text(min_size=1, max_size=200).filter(lambda x: x.strip()),
        department1=st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
        department2=st.text(min_size=1, max_size=100).filter(lambda x: x.strip()),
        username1=st.text(min_size=1, max_size=150).filter(lambda x: x.strip()),
        username2=st.text(min_size=1, max_size=150).filter(lambda x: x.strip())
    )
    def test_property_7_email_uniqueness_constraint(self, email1, email2, name1, name2, 
                                                   department1, department2, username1, username2):
        """
        Property 7: Email Uniqueness Constraint
        For any registration attempt with an existing email address, 
        the system should reject the registration.
        **Feature: internal-job-posting, Property 7: Email Uniqueness Constraint**
        **Validates: Requirements 2.3**
        """
        # Ensure usernames are different
        if username1 == username2:
            username2 = username2 + "_2"
        
        # Create first user and candidate
        user1 = User.objects.create_user(username=username1, email=email1)
        candidate1 = Candidate.objects.create(
            user=user1,
            name=name1,
            email=email1,
            current_department=department1
        )
        
        # Create second user
        user2 = User.objects.create_user(username=username2, email=email2)
        
        if email1 == email2:
            # If emails are the same, second candidate creation should fail
            with self.assertRaises(IntegrityError):
                candidate2 = Candidate(
                    user=user2,
                    name=name2,
                    email=email2,  # Same email as first candidate
                    current_department=department2
                )
                candidate2.save()
        else:
            # If emails are different, second candidate should be created successfully
            candidate2 = Candidate.objects.create(
                user=user2,
                name=name2,
                email=email2,
                current_department=department2
            )
            
            # Verify both candidates exist with different emails
            self.assertEqual(Candidate.objects.count(), 2)
            self.assertNotEqual(candidate1.email, candidate2.email)


class IntegrationTests(TestCase):
    """Integration tests for complete user workflows and business rules."""
    
    def setUp(self):
        """Set up comprehensive test data for integration testing."""
        # Create multiple managers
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
        
        # Create multiple candidates
        self.candidate1_user = User.objects.create_user(
            username='candidate1',
            email='candidate1@example.com',
            password='testpass123'
        )
        self.candidate1 = Candidate.objects.create(
            user=self.candidate1_user,
            name='Alice Johnson',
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
            name='Bob Smith',
            email='candidate2@example.com',
            current_department='Marketing'
        )
        
        # Create positions by different managers
        self.position1 = Position.objects.create(
            title='Senior Software Engineer',
            description='Lead software development projects',
            department='Engineering',
            location='New York',
            status='open',
            created_by=self.manager1
        )
        
        self.position2 = Position.objects.create(
            title='Product Manager',
            description='Manage product roadmap',
            department='Product',
            location='San Francisco',
            status='open',
            created_by=self.manager1
        )
        
        self.position3 = Position.objects.create(
            title='Marketing Specialist',
            description='Execute marketing campaigns',
            department='Marketing',
            location='Remote',
            status='open',
            created_by=self.manager2
        )
        
        self.closed_position = Position.objects.create(
            title='Data Scientist',
            description='Analyze data and build models',
            department='Engineering',
            location='Boston',
            status='closed',
            created_by=self.manager1
        )
        
        self.client = Client()
    
    def test_complete_manager_workflow(self):
        """Test complete manager workflow: create position, manage applications, close position."""
        # Login as manager
        self.client.login(username='manager1', password='testpass123')
        
        # Step 1: Create a new position
        position_data = {
            'title': 'DevOps Engineer',
            'description': 'Manage infrastructure and CI/CD pipelines',
            'department': 'Engineering',
            'location': 'Austin'
        }
        response = self.client.post(reverse('jobposting:position_create'), data=position_data)
        self.assertEqual(response.status_code, 302)
        
        # Verify position was created with correct defaults
        new_position = Position.objects.get(title='DevOps Engineer')
        self.assertEqual(new_position.status, 'open')
        self.assertEqual(new_position.created_by, self.manager1)
        
        # Step 2: View manager dashboard
        response = self.client.get(reverse('jobposting:manager_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'DevOps Engineer')
        
        # Step 3: Simulate candidate applications
        self.client.logout()
        self.client.login(username='candidate1', password='testpass123')
        
        # Apply to the new position
        response = self.client.post(reverse('jobposting:application_create', kwargs={'position_pk': new_position.pk}))
        self.assertEqual(response.status_code, 302)
        
        # Verify application was created
        application = Application.objects.get(candidate=self.candidate1, position=new_position)
        self.assertIsNotNone(application)
        
        # Step 4: Manager views applications
        self.client.logout()
        self.client.login(username='manager1', password='testpass123')
        
        response = self.client.get(reverse('jobposting:manager_applications'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Alice Johnson')
        self.assertContains(response, 'DevOps Engineer')
        
        # Step 5: Manager closes position
        response = self.client.get(reverse('jobposting:position_close', kwargs={'pk': new_position.pk}))
        self.assertEqual(response.status_code, 302)
        
        # Verify position is closed and application is preserved
        new_position.refresh_from_db()
        self.assertEqual(new_position.status, 'closed')
        self.assertTrue(Application.objects.filter(candidate=self.candidate1, position=new_position).exists())
        
        # Step 6: Verify no new applications can be made to closed position
        self.client.logout()
        self.client.login(username='candidate2', password='testpass123')
        
        response = self.client.post(reverse('jobposting:application_create', kwargs={'position_pk': new_position.pk}))
        # Should show form with error message
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'no longer accepting applications')
        
        # Verify no new application was created
        self.assertFalse(Application.objects.filter(candidate=self.candidate2, position=new_position).exists())
    
    def test_complete_candidate_workflow(self):
        """Test complete candidate workflow: browse positions, apply, manage applications."""
        # Use existing candidate from setUp
        new_candidate = self.candidate1
        self.client.login(username='candidate1', password='testpass123')
        
        # Step 1: Browse positions
        response = self.client.get(reverse('jobposting:position_browse'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Senior Software Engineer')
        self.assertContains(response, 'Product Manager')
        self.assertContains(response, 'Marketing Specialist')
        # Closed position should not be visible
        self.assertNotContains(response, 'Data Scientist')
        
        # Step 2: Filter positions by department
        response = self.client.get(reverse('jobposting:position_browse'), {'department': 'Engineering'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Senior Software Engineer')
        self.assertNotContains(response, 'Product Manager')
        self.assertNotContains(response, 'Marketing Specialist')
        
        # Step 3: Apply to multiple positions
        response = self.client.post(reverse('jobposting:application_create', kwargs={'position_pk': self.position1.pk}))
        self.assertEqual(response.status_code, 302)
        
        response = self.client.post(reverse('jobposting:application_create', kwargs={'position_pk': self.position2.pk}))
        self.assertEqual(response.status_code, 302)
        
        # Verify applications were created
        self.assertEqual(Application.objects.filter(candidate=new_candidate).count(), 2)
        
        # Step 4: Try to apply to same position again (should fail)
        response = self.client.post(reverse('jobposting:application_create', kwargs={'position_pk': self.position1.pk}))
        # Should show form with error
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already submitted an application')
        
        # Verify no duplicate application was created
        self.assertEqual(Application.objects.filter(candidate=new_candidate, position=self.position1).count(), 1)
        
        # Step 5: View candidate applications
        response = self.client.get(reverse('jobposting:candidate_applications'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Senior Software Engineer')
        self.assertContains(response, 'Product Manager')
        
        # Step 6: Withdraw an application
        application = Application.objects.get(candidate=new_candidate, position=self.position1)
        response = self.client.get(reverse('jobposting:application_withdraw', kwargs={'pk': application.pk}))
        self.assertEqual(response.status_code, 302)
        
        # Verify application was withdrawn
        self.assertFalse(Application.objects.filter(candidate=new_candidate, position=self.position1).exists())
        self.assertEqual(Application.objects.filter(candidate=new_candidate).count(), 1)
    
    def test_business_rules_enforcement(self):
        """Test that all business rules are properly enforced."""
        # Rule 1: Only managers can create positions
        self.client.login(username='candidate1', password='testpass123')
        response = self.client.get(reverse('jobposting:position_create'))
        self.assertEqual(response.status_code, 403)
        
        # Rule 2: Managers can only see their own positions
        self.client.logout()
        self.client.login(username='manager1', password='testpass123')
        response = self.client.get(reverse('jobposting:position_list'))
        self.assertEqual(response.status_code, 200)
        
        # Should see own positions but not other manager's positions
        positions = response.context['positions']
        manager1_positions = [p for p in positions if p.created_by == self.manager1]
        manager2_positions = [p for p in positions if p.created_by == self.manager2]
        
        self.assertTrue(len(manager1_positions) > 0)
        self.assertEqual(len(manager2_positions), 0)
        
        # Rule 3: Candidates can only apply to open positions
        self.client.logout()
        self.client.login(username='candidate1', password='testpass123')
        
        # Try to apply to closed position - should show form with error
        response = self.client.post(reverse('jobposting:application_create', kwargs={'position_pk': self.closed_position.pk}))
        # Form should show error and stay on same page
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'no longer accepting applications')
        
        # Verify no application was created
        self.assertFalse(Application.objects.filter(candidate=self.candidate1, position=self.closed_position).exists())
        
        # Rule 4: Candidates can only withdraw applications for open positions
        # First create an application to an open position
        Application.objects.create(candidate=self.candidate1, position=self.position1)
        
        # Close the position
        self.position1.status = 'closed'
        self.position1.save()
        
        # Try to withdraw application from closed position
        application = Application.objects.get(candidate=self.candidate1, position=self.position1)
        response = self.client.get(reverse('jobposting:application_withdraw', kwargs={'pk': application.pk}))
        self.assertEqual(response.status_code, 302)
        
        # Verify application was not withdrawn
        self.assertTrue(Application.objects.filter(candidate=self.candidate1, position=self.position1).exists())
        
        # Rule 5: Email uniqueness in candidate registration
        duplicate_registration_data = {
            'username': 'duplicate',
            'email': 'candidate1@example.com',  # Already exists
            'password': 'complexpass123',
            'password_confirm': 'complexpass123',
            'name': 'Duplicate User',
            'current_department': 'HR'
        }
        response = self.client.post(reverse('jobposting:candidate_register'), data=duplicate_registration_data)
        # Should show form with errors
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'An account with this email address already exists')
    
    def test_data_consistency_across_operations(self):
        """Test that data remains consistent across various operations."""
        # Create applications
        app1 = Application.objects.create(candidate=self.candidate1, position=self.position1)
        app2 = Application.objects.create(candidate=self.candidate1, position=self.position2)
        app3 = Application.objects.create(candidate=self.candidate2, position=self.position1)
        
        initial_app_count = Application.objects.count()
        initial_position_count = Position.objects.count()
        initial_candidate_count = Candidate.objects.count()
        
        # Test 1: Updating position preserves applications
        self.client.login(username='manager1', password='testpass123')
        update_data = {
            'title': 'Updated Senior Software Engineer',
            'description': 'Updated description with more detailed information about the role and responsibilities',
            'department': 'Engineering',
            'location': 'Updated Location'
        }
        response = self.client.post(
            reverse('jobposting:position_update', kwargs={'pk': self.position1.pk}), 
            data=update_data
        )
        self.assertEqual(response.status_code, 302)
        
        # Verify applications are preserved
        self.assertEqual(Application.objects.count(), initial_app_count)
        self.assertTrue(Application.objects.filter(candidate=self.candidate1, position=self.position1).exists())
        self.assertTrue(Application.objects.filter(candidate=self.candidate2, position=self.position1).exists())
        
        # Test 2: Closing position preserves applications
        response = self.client.get(reverse('jobposting:position_close', kwargs={'pk': self.position1.pk}))
        self.assertEqual(response.status_code, 302)
        
        # Verify applications are preserved
        self.assertEqual(Application.objects.count(), initial_app_count)
        self.position1.refresh_from_db()
        self.assertEqual(self.position1.status, 'closed')
        
        # Test 3: Reopening position preserves applications
        response = self.client.get(reverse('jobposting:position_reopen', kwargs={'pk': self.position1.pk}))
        self.assertEqual(response.status_code, 302)
        
        # Verify applications are preserved and position is open
        self.assertEqual(Application.objects.count(), initial_app_count)
        self.position1.refresh_from_db()
        self.assertEqual(self.position1.status, 'open')
        
        # Test 4: Application withdrawal maintains data integrity
        self.client.logout()
        self.client.login(username='candidate1', password='testpass123')
        
        response = self.client.get(reverse('jobposting:application_withdraw', kwargs={'pk': app1.pk}))
        self.assertEqual(response.status_code, 302)
        
        # Verify only the specific application was removed
        self.assertEqual(Application.objects.count(), initial_app_count - 1)
        self.assertFalse(Application.objects.filter(pk=app1.pk).exists())
        self.assertTrue(Application.objects.filter(pk=app2.pk).exists())
        self.assertTrue(Application.objects.filter(pk=app3.pk).exists())
        
        # Test 5: Cross-user data isolation
        # Candidate 1 should not be able to withdraw candidate 2's application
        response = self.client.get(reverse('jobposting:application_withdraw', kwargs={'pk': app3.pk}))
        self.assertEqual(response.status_code, 404)  # Should not find the application
        
        # Verify application still exists
        self.assertTrue(Application.objects.filter(pk=app3.pk).exists())
    
    def test_manager_application_filtering_and_statistics(self):
        """Test manager application filtering and dashboard statistics."""
        # Create applications from different candidates and departments
        Application.objects.create(candidate=self.candidate1, position=self.position1)  # Engineering -> Engineering
        Application.objects.create(candidate=self.candidate1, position=self.position2)  # Engineering -> Product
        Application.objects.create(candidate=self.candidate2, position=self.position1)  # Marketing -> Engineering
        
        self.client.login(username='manager1', password='testpass123')
        
        # Test 1: Manager dashboard statistics
        response = self.client.get(reverse('jobposting:manager_dashboard'))
        self.assertEqual(response.status_code, 200)
        
        context = response.context
        self.assertEqual(context['total_positions'], 3)  # position1, position2, closed_position
        self.assertEqual(context['open_positions'], 2)   # position1, position2
        self.assertEqual(context['closed_positions'], 1) # closed_position
        self.assertEqual(context['total_applications'], 3)
        
        # Test 2: Filter applications by position
        response = self.client.get(
            reverse('jobposting:manager_applications'), 
            {'position': self.position1.pk}
        )
        self.assertEqual(response.status_code, 200)
        applications = response.context['applications']
        self.assertEqual(len(applications), 2)  # Both candidates applied to position1
        
        # Test 3: Filter applications by candidate department
        response = self.client.get(
            reverse('jobposting:manager_applications'), 
            {'department': 'Engineering'}
        )
        self.assertEqual(response.status_code, 200)
        applications = response.context['applications']
        self.assertEqual(len(applications), 2)  # candidate1 (Engineering) applied to 2 positions
        
        # Test 4: Filter applications by position status
        response = self.client.get(
            reverse('jobposting:manager_applications'), 
            {'position_status': 'open'}
        )
        self.assertEqual(response.status_code, 200)
        applications = response.context['applications']
        self.assertEqual(len(applications), 3)  # All applications are to open positions
        
        # Test 5: View specific position applications
        response = self.client.get(
            reverse('jobposting:position_applications', kwargs={'position_pk': self.position1.pk})
        )
        self.assertEqual(response.status_code, 200)
        applications = response.context['applications']
        self.assertEqual(len(applications), 2)
        self.assertEqual(response.context['application_count'], 2)
    
    def test_error_handling_and_edge_cases(self):
        """Test error handling and edge cases."""
        # Test 1: Access non-existent position
        self.client.login(username='candidate1', password='testpass123')
        response = self.client.get(reverse('jobposting:application_create', kwargs={'position_pk': 99999}))
        self.assertEqual(response.status_code, 302)  # Should redirect with error
        
        # Test 2: Manager trying to access other manager's position
        self.client.logout()
        self.client.login(username='manager2', password='testpass123')
        response = self.client.get(reverse('jobposting:position_update', kwargs={'pk': self.position1.pk}))
        self.assertEqual(response.status_code, 404)  # Should not find position
        
        # Test 3: Candidate trying to withdraw non-existent application
        self.client.logout()
        self.client.login(username='candidate1', password='testpass123')
        response = self.client.get(reverse('jobposting:application_withdraw', kwargs={'pk': 99999}))
        self.assertEqual(response.status_code, 404)
        
        # Test 4: Invalid form submissions
        self.client.logout()
        self.client.login(username='manager1', password='testpass123')
        
        # Try to create position with missing required fields
        invalid_position_data = {
            'title': '',  # Empty title
            'description': 'Valid description',
            'department': 'Engineering',
            'location': 'New York'
        }
        response = self.client.post(reverse('jobposting:position_create'), data=invalid_position_data)
        self.assertEqual(response.status_code, 200)  # Should stay on form with errors
        self.assertFormError(response, 'form', 'title', 'This field is required.')
        
        # Test 5: Unauthenticated access to protected views
        self.client.logout()
        
        protected_urls = [
            reverse('jobposting:position_create'),
            reverse('jobposting:position_list'),
            reverse('jobposting:manager_dashboard'),
            reverse('jobposting:position_browse'),
            reverse('jobposting:candidate_applications'),
        ]
        
        for url in protected_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)  # Should redirect to login
            self.assertIn('/login/', response.url)


class PositionBrowsingCheckpointTests(TestCase):
    """Checkpoint tests to verify position browsing functionality works correctly."""
    
    def setUp(self):
        """Set up test data for position browsing tests."""
        # Create manager user
        self.manager_user = User.objects.create_user(
            username='manager',
            email='manager@example.com',
            password='testpass123',
            is_staff=True
        )
        
        # Create candidate user and profile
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
        
        # Create test positions
        self.open_position_1 = Position.objects.create(
            title='Software Engineer',
            description='Develop software applications',
            department='Engineering',
            location='New York',
            status='open',
            created_by=self.manager_user
        )
        
        self.open_position_2 = Position.objects.create(
            title='Product Manager',
            description='Manage product development',
            department='Product',
            location='San Francisco',
            status='open',
            created_by=self.manager_user
        )
        
        self.closed_position = Position.objects.create(
            title='Data Scientist',
            description='Analyze data and build models',
            department='Engineering',
            location='New York',
            status='closed',
            created_by=self.manager_user
        )
        
        self.client = Client()
    
    def test_position_creation_by_manager(self):
        """Test that managers can create positions successfully."""
        self.client.login(username='manager', password='testpass123')
        
        position_data = {
            'title': 'DevOps Engineer',
            'description': 'Manage infrastructure and deployments',
            'department': 'Engineering',
            'location': 'Remote'
        }
        
        response = self.client.post(reverse('jobposting:position_create'), data=position_data)
        
        # Should redirect to position list after successful creation
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('jobposting:position_list'))
        
        # Verify position was created
        position = Position.objects.get(title='DevOps Engineer')
        self.assertEqual(position.description, 'Manage infrastructure and deployments')
        self.assertEqual(position.department, 'Engineering')
        self.assertEqual(position.location, 'Remote')
        self.assertEqual(position.status, 'open')  # Should default to open
        self.assertEqual(position.created_by, self.manager_user)
    
    def test_position_browsing_by_candidate(self):
        """Test that candidates can browse open positions."""
        self.client.login(username='candidate', password='testpass123')
        
        response = self.client.get(reverse('jobposting:position_browse'))
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Software Engineer')
        self.assertContains(response, 'Product Manager')
        # Closed position should not be visible
        self.assertNotContains(response, 'Data Scientist')
        
        # Check context data
        self.assertEqual(len(response.context['positions']), 2)
        self.assertEqual(response.context['total_open_positions'], 2)
        self.assertEqual(response.context['filtered_count'], 2)
    
    def test_position_filtering_by_department(self):
        """Test that position filtering by department works correctly."""
        self.client.login(username='candidate', password='testpass123')
        
        # Filter by Engineering department
        response = self.client.get(reverse('jobposting:position_browse'), {'department': 'Engineering'})
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Software Engineer')
        self.assertNotContains(response, 'Product Manager')
        self.assertEqual(len(response.context['positions']), 1)
        self.assertEqual(response.context['filtered_count'], 1)
    
    def test_position_filtering_by_location(self):
        """Test that position filtering by location works correctly."""
        self.client.login(username='candidate', password='testpass123')
        
        # Filter by New York location
        response = self.client.get(reverse('jobposting:position_browse'), {'location': 'New York'})
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Software Engineer')
        self.assertNotContains(response, 'Product Manager')
        self.assertEqual(len(response.context['positions']), 1)
        self.assertEqual(response.context['filtered_count'], 1)
    
    def test_position_filtering_by_department_and_location(self):
        """Test that position filtering by both department and location works correctly."""
        self.client.login(username='candidate', password='testpass123')
        
        # Filter by Engineering department and New York location
        response = self.client.get(reverse('jobposting:position_browse'), {
            'department': 'Engineering',
            'location': 'New York'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Software Engineer')
        self.assertNotContains(response, 'Product Manager')
        self.assertEqual(len(response.context['positions']), 1)
        self.assertEqual(response.context['filtered_count'], 1)
    
    def test_role_based_access_control_manager_views(self):
        """Test that only managers can access manager-specific views."""
        # Test unauthenticated access
        response = self.client.get(reverse('jobposting:position_list'))
        self.assertEqual(response.status_code, 302)  # Should redirect to login
        
        response = self.client.get(reverse('jobposting:position_create'))
        self.assertEqual(response.status_code, 302)  # Should redirect to login
        
        # Test candidate access to manager views
        self.client.login(username='candidate', password='testpass123')
        
        response = self.client.get(reverse('jobposting:position_list'))
        self.assertEqual(response.status_code, 403)  # Should be forbidden
        
        response = self.client.get(reverse('jobposting:position_create'))
        self.assertEqual(response.status_code, 403)  # Should be forbidden
        
        # Test manager access
        self.client.login(username='manager', password='testpass123')
        
        response = self.client.get(reverse('jobposting:position_list'))
        self.assertEqual(response.status_code, 200)  # Should be allowed
        
        response = self.client.get(reverse('jobposting:position_create'))
        self.assertEqual(response.status_code, 200)  # Should be allowed
    
    def test_role_based_access_control_candidate_views(self):
        """Test that only candidates can access candidate-specific views."""
        # Test unauthenticated access
        response = self.client.get(reverse('jobposting:position_browse'))
        self.assertEqual(response.status_code, 302)  # Should redirect to login
        
        # Test manager access to candidate views (should be forbidden)
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(reverse('jobposting:position_browse'))
        self.assertEqual(response.status_code, 403)  # Should be forbidden
        
        # Test candidate access
        self.client.login(username='candidate', password='testpass123')
        response = self.client.get(reverse('jobposting:position_browse'))
        self.assertEqual(response.status_code, 200)  # Should be allowed
    
    def test_position_status_visibility(self):
        """Test that only open positions are visible to candidates."""
        self.client.login(username='candidate', password='testpass123')
        
        # Initially, should see 2 open positions
        response = self.client.get(reverse('jobposting:position_browse'))
        self.assertEqual(len(response.context['positions']), 2)
        
        # Close one position
        self.open_position_1.status = 'closed'
        self.open_position_1.save()
        
        # Should now see only 1 open position
        response = self.client.get(reverse('jobposting:position_browse'))
        self.assertEqual(len(response.context['positions']), 1)
        self.assertContains(response, 'Product Manager')
        self.assertNotContains(response, 'Software Engineer')
    
    def test_application_status_display(self):
        """Test that application status is correctly displayed to candidates."""
        self.client.login(username='candidate', password='testpass123')
        
        # Create an application
        Application.objects.create(
            candidate=self.candidate,
            position=self.open_position_1
        )
        
        response = self.client.get(reverse('jobposting:position_browse'))
        
        # Check that applied position IDs are in context
        self.assertIn('applied_position_ids', response.context)
        self.assertIn(self.open_position_1.id, response.context['applied_position_ids'])
        self.assertNotIn(self.open_position_2.id, response.context['applied_position_ids'])
    
    def test_manager_can_only_see_own_positions(self):
        """Test that managers can only see positions they created."""
        # Create another manager
        other_manager = User.objects.create_user(
            username='other_manager',
            email='other@example.com',
            password='testpass123',
            is_staff=True
        )
        
        # Create position by other manager
        Position.objects.create(
            title='Other Position',
            description='Position by other manager',
            department='HR',
            location='Boston',
            status='open',
            created_by=other_manager
        )
        
        # Login as original manager
        self.client.login(username='manager', password='testpass123')
        response = self.client.get(reverse('jobposting:position_list'))
        
        # Should only see own positions (3 positions created in setUp)
        self.assertEqual(len(response.context['positions']), 3)
        self.assertNotContains(response, 'Other Position')
        
        # Login as other manager
        self.client.login(username='other_manager', password='testpass123')
        response = self.client.get(reverse('jobposting:position_list'))
        
        # Should only see own position
        self.assertEqual(len(response.context['positions']), 1)
        self.assertContains(response, 'Other Position')
