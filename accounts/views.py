"""
accounts/views.py - Person 2 (authentication).

signup  : registration (guests only), then redirect to the login page.
login   : Django's LoginView. Users go to the catalogue, admins to the admin book list.
logout  : Django's LogoutView, POST only (a GET request gets "405 Method Not Allowed").
"""
from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.http import HttpResponseRedirect, JsonResponse
from django.urls import NoReverseMatch, reverse, reverse_lazy
from django.views.decorators.http import require_GET
from django.views.generic import FormView

from .forms import LoginForm, SignUpForm
from .models import User

# Where each role lands after login. If Person 5 uses another URL name for the admin
# book list, change ADMIN_HOME here (it is the only place).
USER_HOME = 'library:book_list'
ADMIN_HOME = 'library:admin_book_list'

# "Remember Me" keeps the session for 14 days. Without it the session lasts
# SESSION_COOKIE_AGE seconds (set in settings.py) and is renewed on every request.
REMEMBER_ME_AGE = 60 * 60 * 24 * 14


@require_GET
def signup_availability(request):
    """Check signup field availability for browser feedback; signup rechecks on POST."""
    username = request.GET.get('username', '').strip()
    email = request.GET.get('email', '').strip()
    return JsonResponse({
        'username_available': not username or not User.objects.filter(username__iexact=username).exists(),
        'email_available': not email or not User.objects.filter(email__iexact=email).exists(),
    })


def home_url_for(user):
    """Home page of a logged-in user, chosen by role."""
    if user.is_authenticated and user.role == User.Role.ADMIN:
        try:
            return reverse(ADMIN_HOME)
        except NoReverseMatch:
            # The admin book list is Person 5's page. Until it exists the admin
            # lands on the catalogue instead of getting an error.
            pass
    return reverse(USER_HOME)


class SignUpView(FormView):
    template_name = 'accounts/signup.html'
    form_class = SignUpForm
    success_url = reverse_lazy('accounts:login')

    def dispatch(self, request, *args, **kwargs):
        # A logged-in user cannot open the sign-up page.
        if request.user.is_authenticated:
            return HttpResponseRedirect(home_url_for(request.user))
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.save()
        messages.success(self.request, 'Account created successfully. Please log in.')
        return super().form_valid(form)


class CustomLoginView(auth_views.LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    # A logged-in user who opens the login page is sent to their home page.
    redirect_authenticated_user = True

    def get_default_redirect_url(self):
        return home_url_for(self.request.user)

    def form_valid(self, form):
        response = super().form_valid(form)
        if form.cleaned_data.get('remember_me'):
            self.request.session.set_expiry(REMEMBER_ME_AGE)
        messages.success(self.request, 'Welcome back, %s.' % form.get_user().get_username())
        return response


class CustomLogoutView(auth_views.LogoutView):
    next_page = reverse_lazy('accounts:login')

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        # The session was flushed by logout(); the message goes into the new one.
        messages.success(request, 'You have been logged out.')
        return response
