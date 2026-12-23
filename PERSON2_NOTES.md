# Person 2 - Authentication: integration notes

Files (same paths as in the project):
  accounts/forms.py, accounts/views.py, accounts/urls.py, accounts/tests.py
  templates/accounts/login.html, templates/accounts/signup.html
No model change and no new migration is needed. Run the tests with:  python manage.py test accounts

URLs (namespace `accounts`):  signup/ -> accounts:signup | login/ -> accounts:login | logout/ -> accounts:logout (POST only)

## 1. Add to config/settings.py (Person 1's file - I did not edit it)
```python
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'library:book_list'
LOGOUT_REDIRECT_URL = 'accounts:login'
SESSION_COOKIE_AGE = 60 * 30        # session expires after 30 minutes without activity
SESSION_SAVE_EVERY_REQUEST = True   # ...and the 30 minutes restart on every request
```
"Remember Me" on the login form keeps the session for 14 days instead.

## 2. templates/base.html (Person 6) must show Django messages
```html
{% if messages %}
  {% for message in messages %}
    <div class="alert alert-{{ message.tags }}" role="status">{{ message }}</div>
  {% endfor %}
{% endif %}
```
`.alert-success` already exists in style.css. Add `.alert-error` (not in style.css yet):
```css
.alert-error { background-color: #fee2e2; color: var(--danger); border: 1px solid #fecaca; }
```

## 3. templates/_navbar.html (Person 6): Logout must be a POST form
```html
<form method="post" action="{% url 'accounts:logout' %}">
  {% csrf_token %}
  <button type="submit" class="btn btn-secondary btn-logout">Logout</button>
</form>
```
Login / Register links: `{% url 'accounts:login' %}` and `{% url 'accounts:signup' %}`.

## 4. Admin home page (Person 5)
After login an admin is sent to the URL named `library:admin_book_list`. That name is set once, as
`ADMIN_HOME` at the top of accounts/views.py. Until Person 5 adds a route with that name, admins land on
the catalogue instead of getting an error. If Person 5 picks another name, change that one line.

## 5. For Person 6 (client-side JavaScript)
The templates already carry the Phase 2 HTML5 rules (required, minlength, maxlength, pattern, title),
so they work without any JavaScript. The field ids/names are now Django's:
  username -> #id_username | email -> #id_email | password -> #id_password1 | confirm -> #id_password2 (name password2)
  role -> #id_role | login: #id_username, #id_password, #id_remember_me
The localStorage-based checks (isUsernameTaken, isEmailTaken) must not be migrated: uniqueness is now checked
on the server. Only the interface rules are worth keeping in static/js (confirm password equals password,
whitespace-only text).

## Rules implemented (server side, accounts/forms.py)
Username 3-20 chars, letters/digits/underscore, unique ignoring case | Email required, valid, unique ignoring case |
Password 8+ chars with uppercase, lowercase and digit (the validators in settings.py still run as well) |
Role limited to User/Admin | is_staff and is_superuser are always False for registered accounts |
Login: one generic message "Invalid username or password", username matched ignoring case |
Logged-in users are redirected away from login and signup | Logout is POST only.
