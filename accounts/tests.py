"""
accounts/tests.py - Person 2 (authentication).
Run with:  python manage.py test accounts

The tests render the real login/signup templates. If Person 6's templates/base.html does not
exist yet, a tiny stand-in base.html (loaded last, so the real one always wins) is used.
"""
from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

User = get_user_model()

FALLBACK_BASE = (
    '<html><head><title>{% block title %}{% endblock %}</title></head><body>'
    '{% for message in messages %}<p class="msg {{ message.tags }}">{{ message }}</p>{% endfor %}'
    '{% block content %}{% endblock %}</body></html>'
)

TEST_TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [settings.BASE_DIR / 'templates'],
    'OPTIONS': {
        'context_processors': [
            'django.template.context_processors.request',
            'django.contrib.auth.context_processors.auth',
            'django.contrib.messages.context_processors.messages',
        ],
        'loaders': [
            'django.template.loaders.filesystem.Loader',
            'django.template.loaders.app_directories.Loader',
            ('django.template.loaders.locmem.Loader', {'base.html': FALLBACK_BASE}),
        ],
    },
}]

PASSWORD = 'Passw0rdA'


def signup_data(**overrides):
    data = {
        'username': 'sara_01',
        'email': 'sara@example.com',
        'password1': PASSWORD,
        'password2': PASSWORD,
        'role': 'User',
    }
    data.update(overrides)
    return data


@override_settings(TEMPLATES=TEST_TEMPLATES)
class SignUpTests(TestCase):
    url = '/accounts/signup/'

    def field_errors(self, response, field):
        return response.context['form'].errors.get(field, [])

    def test_page_loads_for_guest(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_valid_signup_creates_user_and_redirects_to_login(self):
        response = self.client.post(self.url, signup_data(), follow=True)
        self.assertRedirects(response, reverse('accounts:login'))
        user = User.objects.get(username='sara_01')
        self.assertEqual(user.role, 'User')
        self.assertEqual(user.email, 'sara@example.com')
        self.assertNotEqual(user.password, PASSWORD)  # hashed
        self.assertTrue(user.check_password(PASSWORD))
        self.assertIn('Account created successfully', [str(m) for m in response.context['messages']][0])

    def test_admin_role_can_be_chosen(self):
        self.client.post(self.url, signup_data(username='boss_1', email='b@example.com', role='Admin'))
        self.assertEqual(User.objects.get(username='boss_1').role, 'Admin')

    def test_username_rules(self):
        for bad in ['ab', 'a' * 21, 'bad name', 'bad-name', 'bad.name', 'bad@name', '   ']:
            with self.subTest(username=bad):
                response = self.client.post(self.url, signup_data(username=bad))
                self.assertEqual(response.status_code, 200)
                self.assertTrue(self.field_errors(response, 'username'))
        self.assertEqual(User.objects.count(), 0)

    def test_username_boundaries_are_accepted(self):
        self.client.post(self.url, signup_data(username='abc', email='a@example.com'))
        self.client.post(self.url, signup_data(username='a' * 20, email='b@example.com'))
        self.assertEqual(User.objects.count(), 2)

    def test_username_unique_ignoring_case(self):
        User.objects.create_user('Sara_01', 'other@example.com', PASSWORD)
        response = self.client.post(self.url, signup_data(username='sara_01'))
        self.assertIn('This username is already taken.', self.field_errors(response, 'username'))

    def test_email_rules(self):
        for bad in ['', 'not-an-email', 'a@b']:
            with self.subTest(email=bad):
                response = self.client.post(self.url, signup_data(email=bad))
                self.assertTrue(self.field_errors(response, 'email'))
        self.assertEqual(User.objects.count(), 0)

    def test_email_unique_ignoring_case(self):
        User.objects.create_user('someone', 'Sara@Example.com', PASSWORD)
        response = self.client.post(self.url, signup_data(email='SARA@example.COM'))
        self.assertIn('This email is already registered.', self.field_errors(response, 'email'))

    def test_password_rules(self):
        for bad in ['Ab1', 'alllowercase1', 'ALLUPPERCASE1', 'NoDigitsHere']:
            with self.subTest(password=bad):
                response = self.client.post(self.url, signup_data(password1=bad, password2=bad))
                self.assertTrue(self.field_errors(response, 'password1'))
        self.assertEqual(User.objects.count(), 0)

    def test_password_confirmation_must_match(self):
        response = self.client.post(self.url, signup_data(password2='Different1A'))
        self.assertTrue(self.field_errors(response, 'password2'))
        self.assertEqual(User.objects.count(), 0)

    def test_role_is_required_and_limited_to_user_or_admin(self):
        for bad in ['', 'Superuser', 'Staff', 'admin', 'user']:
            with self.subTest(role=bad):
                response = self.client.post(self.url, signup_data(role=bad))
                self.assertTrue(self.field_errors(response, 'role'))
        self.assertEqual(User.objects.count(), 0)

    def test_cannot_register_as_staff_or_superuser(self):
        self.client.post(self.url, signup_data(is_staff='on', is_superuser='on', role='Admin'))
        user = User.objects.get(username='sara_01')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_logged_in_user_is_redirected_away(self):
        User.objects.create_user('sara_01', 's@example.com', PASSWORD)
        self.client.login(username='sara_01', password=PASSWORD)
        self.assertRedirects(self.client.get(self.url), reverse('library:book_list'),
                             fetch_redirect_response=False)

    def test_csrf_is_enforced(self):
        from django.test import Client
        strict = Client(enforce_csrf_checks=True)
        self.assertEqual(strict.post(self.url, signup_data()).status_code, 403)


class SignupAvailabilityTests(TestCase):
    def test_signup_field_availability_is_case_insensitive(self):
        User.objects.create_user('sara_01', 'Sara@example.com', PASSWORD)
        response = self.client.get(reverse('accounts:availability'), {
            'username': 'SARA_01', 'email': 'sara@EXAMPLE.com',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            'username_available': False, 'email_available': False,
        })

    def test_blank_signup_fields_are_available(self):
        response = self.client.get(reverse('accounts:availability'))
        self.assertEqual(response.json(), {
            'username_available': True, 'email_available': True,
        })


@override_settings(TEMPLATES=TEST_TEMPLATES)
class LoginTests(TestCase):
    url = '/accounts/login/'

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user('sara_01', 'sara@example.com', PASSWORD, role='User')
        cls.admin = User.objects.create_user('boss_1', 'boss@example.com', PASSWORD, role='Admin')

    def test_page_loads_for_guest(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_user_goes_to_catalogue(self):
        response = self.client.post(self.url, {'username': 'sara_01', 'password': PASSWORD})
        self.assertRedirects(response, reverse('library:book_list'), fetch_redirect_response=False)

    def test_admin_goes_to_admin_book_list_when_it_exists(self):
        # Person 5's route may not exist yet, so point ADMIN_HOME at a route that does.
        with mock.patch('accounts.views.ADMIN_HOME', 'admin:index'):
            response = self.client.post(self.url, {'username': 'boss_1', 'password': PASSWORD})
        self.assertRedirects(response, reverse('admin:index'), fetch_redirect_response=False)

    def test_admin_falls_back_to_catalogue_while_admin_list_is_missing(self):
        with mock.patch('accounts.views.ADMIN_HOME', 'library:does_not_exist'):
            response = self.client.post(self.url, {'username': 'boss_1', 'password': PASSWORD})
        self.assertRedirects(response, reverse('library:book_list'), fetch_redirect_response=False)

    def test_username_is_case_insensitive(self):
        response = self.client.post(self.url, {'username': 'SARA_01', 'password': PASSWORD})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(int(self.client.session['_auth_user_id']), self.user.pk)

    def test_wrong_password_and_unknown_user_give_the_same_message(self):
        wrong = self.client.post(self.url, {'username': 'sara_01', 'password': 'WrongPass1'})
        unknown = self.client.post(self.url, {'username': 'nobody', 'password': PASSWORD})
        for response in (wrong, unknown):
            self.assertEqual(response.status_code, 200)
            self.assertEqual(list(response.context['form'].non_field_errors()),
                             ['Invalid username or password'])
            self.assertNotIn('_auth_user_id', self.client.session)

    def test_blank_fields_are_rejected(self):
        response = self.client.post(self.url, {'username': '', 'password': ''})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)

    def test_logged_in_user_is_redirected_from_login_page(self):
        self.client.login(username='sara_01', password=PASSWORD)
        self.assertRedirects(self.client.get(self.url), reverse('library:book_list'),
                             fetch_redirect_response=False)

    def test_next_parameter_is_followed_when_safe(self):
        response = self.client.post(self.url + '?next=/books/1/',
                                    {'username': 'sara_01', 'password': PASSWORD, 'next': '/books/1/'})
        self.assertRedirects(response, '/books/1/', fetch_redirect_response=False)

    def test_unsafe_next_parameter_is_ignored(self):
        response = self.client.post(self.url, {'username': 'sara_01', 'password': PASSWORD,
                                               'next': 'https://evil.example.com/'})
        self.assertRedirects(response, reverse('library:book_list'), fetch_redirect_response=False)

    def test_protected_page_redirects_guest_to_login(self):
        response = self.client.get('/books/')
        self.assertRedirects(response, '/accounts/login/?next=/books/', fetch_redirect_response=False)

    def test_welcome_message(self):
        response = self.client.post(self.url, {'username': 'sara_01', 'password': PASSWORD}, follow=True)
        self.assertIn('Welcome back, sara_01.', [str(m) for m in response.context['messages']])

    def test_remember_me_keeps_session_for_14_days(self):
        self.client.post(self.url, {'username': 'sara_01', 'password': PASSWORD, 'remember_me': 'on'})
        self.assertEqual(self.client.session.get_expiry_age(), 60 * 60 * 24 * 14)

    def test_without_remember_me_the_default_session_age_is_used(self):
        self.client.post(self.url, {'username': 'sara_01', 'password': PASSWORD})
        self.assertEqual(self.client.session.get_expiry_age(), settings.SESSION_COOKIE_AGE)


@override_settings(TEMPLATES=TEST_TEMPLATES)
class LogoutTests(TestCase):
    url = '/accounts/logout/'

    def setUp(self):
        User.objects.create_user('sara_01', 'sara@example.com', PASSWORD)
        self.client.login(username='sara_01', password=PASSWORD)

    def test_get_is_not_allowed_and_keeps_the_session(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)

    def test_post_logs_out_and_redirects_to_login_with_message(self):
        response = self.client.post(self.url, follow=True)
        self.assertRedirects(response, reverse('accounts:login'))
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertIn('You have been logged out.', [str(m) for m in response.context['messages']])

    def test_csrf_is_enforced(self):
        from django.test import Client
        strict = Client(enforce_csrf_checks=True)
        strict.login(username='sara_01', password=PASSWORD)
        self.assertEqual(strict.post(self.url).status_code, 403)
