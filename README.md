# Online Library - Phase 3

A Django application for browsing a book catalogue, account registration and login, borrowing and returning books, and role protected book management.

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Apply the database migrations with `python manage.py migrate`.
4. Optionally create a Django site administrator with `python manage.py createsuperuser` (this is separate from the app's Admin role).
5. Start the development server with `python manage.py runserver` and open `http://127.0.0.1:8000/`.

The project uses SQLite by default. New public registrations may choose the app role User or Admin; only Admin-role accounts can access the project's book management pages. Django staff/superuser privileges are not granted by public registration. The Django `/admin/` site remains available to Django staff accounts.

## Main routes

| Route | Purpose | Access |
|---|---|---|
| `/` | Home | Public |
| `/accounts/signup/` | Registration | Guests |
| `/accounts/availability/` | Signup username/email availability feedback | GET |
| `/accounts/login/` | Login | Guests |
| `/accounts/logout/` | Logout (POST) | Signed in |
| `/books/` | Catalogue and combined search | Signed in |
| `/books/<id>/` | Book details | Signed in |
| `/books/<id>/borrow/` | Borrow (POST) | Signed in |
| `/books/<id>/return/` | Return (POST) | Signed in borrower |
| `/my-books/` | Current user's borrowed books | Signed in |
| `/manage/books/` | Book list and CRUD links | App Admin role |

## Data model and validation

- `accounts.User` extends Django `AbstractUser` and adds a `role` choice: User or Admin. Django staff and superuser flags remain separate.
- `library.Book` stores title, author, category, description, status, borrower, and borrow date. Its borrower relation uses `SET_NULL` so deleting a user does not delete their books. Categories have six choices; status is Available or Borrowed.
- Registration validates usernames (3-20 letters, digits, underscores; case-insensitive uniqueness), email format and case-insensitive uniqueness, and passwords (8+ characters with uppercase, lowercase, and digit). Registration cannot set staff or superuser flags.
- Admin book forms validate title (2-100 characters), author (letters, spaces, dots, hyphens), category, and description (20-500 characters). Status and borrower fields are excluded; new books start Available.
- Borrow and return endpoints require POST and CSRF. Borrow uses a conditional database update, so only one request can claim an available book. Return only succeeds for its current borrower and clears borrower/date fields.

## Static assets and templates

Django serves assets from `static/`; browser form validation is in `static/js/` and styles are in `static/css/`. Django templates live under `templates/`, use `base.html` and `_navbar.html`, and include CSRF tokens in POST forms. JavaScript does not store application data or make authorization decisions. Django enforces authentication, permissions, validation, and persistence.

## Tests and checks

Run `python manage.py check` for project configuration checks and `python manage.py test` for authentication and library workflow tests.
