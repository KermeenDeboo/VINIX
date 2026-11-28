
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse


class SecureLoginSystemTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='StrongTestPassword!2026'
        )

    # 1. Successful Login
    def test_user_login_success(self):
        response = self.client.post(
            reverse('login'),
            {
                'username': 'testuser',
                'password': 'StrongTestPassword!2026'
            }
        )

        self.assertRedirects(response, reverse('dashboard'))

    # 2. Invalid Login Rejection
    def test_invalid_login_rejected(self):
        response = self.client.post(
            reverse('login'),
            {
                'username': 'testuser',
                'password': 'WrongPassword123!'
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    # 3. Dashboard Requires Authentication
    def test_dashboard_requires_authentication(self):
        response = self.client.get(reverse('dashboard'))

        self.assertRedirects(
            response,
            '/login/?next=/dashboard/'
        )

    # 4. Authenticated User Can Access Dashboard
    def test_authenticated_user_can_access_dashboard(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)

    # 5. Logout Ends Session
    def test_logout_ends_session(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('login'))

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )

    # 6. Successful User Registration
    def test_user_registration_success(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'newtestuser',
                'email': 'newtest@example.com',
                'password': 'StrongTestPassword!2026',
                'confirm_password': 'StrongTestPassword!2026'
            }
        )

        self.assertRedirects(response, reverse('login'))

        new_user = User.objects.get(username='newtestuser')

        self.assertTrue(
            new_user.check_password('StrongTestPassword!2026')
        )

    # 7. Duplicate Username Registration Rejected
    def test_duplicate_username_registration_rejected(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'testuser',
                'email': 'another@example.com',
                'password': 'StrongTestPassword!2026',
                'confirm_password': 'StrongTestPassword!2026'
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            User.objects.filter(username='testuser').count(),
            1
        )

    # 8. Password Mismatch Registration Rejected
    def test_password_mismatch_registration_rejected(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'mismatchuser',
                'email': 'mismatch@example.com',
                'password': 'StrongTestPassword!2026',
                'confirm_password': 'DifferentPassword!2026'
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            User.objects.filter(username='mismatchuser').exists()
        )
