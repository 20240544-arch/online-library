"""
accounts/forms.py - Person 2 (authentication).

SignUpForm  : subclass of UserCreationForm, all server-side sign-up rules.
LoginForm   : subclass of AuthenticationForm, generic error + case-insensitive username.

The HTML5 attributes added to the widgets (required, minlength, maxlength, pattern, title)
mirror the Phase 2 client-side rules. They are only a convenience: every rule is checked
again here on the server.
"""
import re

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User

USERNAME_REGEX = re.compile(r'^[A-Za-z0-9_]{3,20}$')
USERNAME_HELP = '3 to 20 characters: letters, digits and underscores only.'
PASSWORD_HELP = 'At least 8 characters, with an uppercase letter, a lowercase letter and a digit.'
PASSWORD_PATTERN = r'(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).{8,}'


class SignUpForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        max_length=254,
        widget=forms.EmailInput(attrs={
            'class': 'input-field',
            'placeholder': 'Email Address',
            'autocomplete': 'email',
        }),
    )
    # Only the two roles of the User model can be chosen. Staff / superuser are not in the form.
    role = forms.ChoiceField(
        required=True,
        choices=[('', 'Select your role'),
                 (User.Role.USER, 'User'),
                 (User.Role.ADMIN, 'Administrator')],
        widget=forms.Select(attrs={'class': 'input-field'}),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['username'].widget.attrs.update({
            'class': 'input-field',
            'placeholder': 'Username',
            'autocomplete': 'username',
            'minlength': '3',
            'maxlength': '20',
            'pattern': '[A-Za-z0-9_]+',
            'title': USERNAME_HELP,
        })
        self.fields['username'].help_text = ''

        self.fields['password1'].widget.attrs.update({
            'class': 'input-field',
            'placeholder': 'Password',
            'autocomplete': 'new-password',
            'minlength': '8',
            'pattern': PASSWORD_PATTERN,
            'title': PASSWORD_HELP,
        })
        self.fields['password1'].help_text = ''

        self.fields['password2'].widget.attrs.update({
            'class': 'input-field',
            'placeholder': 'Confirm Password',
            'autocomplete': 'new-password',
        })
        self.fields['password2'].help_text = ''

    # ---- username: 3-20 chars, letters/digits/underscore, unique ignoring case ----
    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if not USERNAME_REGEX.match(username):
            raise forms.ValidationError(USERNAME_HELP)
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    # ---- email: required, valid, unique ignoring case ----
    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip()
        if not email:
            raise forms.ValidationError('Email is required.')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    # ---- password: 8+ chars, uppercase, lowercase and a digit ----
    # (the validators in AUTH_PASSWORD_VALIDATORS still run too, from UserCreationForm)
    def clean_password1(self):
        password = self.cleaned_data.get('password1', '')
        if (len(password) < 8
                or not re.search(r'[a-z]', password)
                or not re.search(r'[A-Z]', password)
                or not re.search(r'[0-9]', password)):
            raise forms.ValidationError(PASSWORD_HELP)
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        # Never trust the form for privileges: a registered account is never staff or superuser.
        user.is_staff = False
        user.is_superuser = False
        user.role = self.cleaned_data['role']
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    remember_me = forms.BooleanField(required=False, label='Remember Me')

    # One generic message for every failure, so nobody learns which field was wrong.
    error_messages = {
        **AuthenticationForm.error_messages,
        'invalid_login': 'Invalid username or password',
    }

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'input-field',
            'placeholder': 'Username',
            'autocomplete': 'username',
        })
        self.fields['password'].widget.attrs.update({
            'class': 'input-field',
            'placeholder': 'Password',
            'autocomplete': 'current-password',
        })

    # Login ignores the case of the username (usernames are unique ignoring case).
    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if User.objects.filter(username=username).exists():
            return username
        match = User.objects.filter(username__iexact=username).first()
        return match.get_username() if match else username
