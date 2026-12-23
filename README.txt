ONLINE LIBRARY - PHASE 3
========================

INSTALL AND RUN
---------------
1. Use Python compatible with the Django version pinned in requirements.txt.
2. Create/activate a virtual environment and run: pip install -r requirements.txt
3. Run: python manage.py migrate
4. Run: python manage.py runserver
5. Open http://127.0.0.1:8000/
6. Optional Django staff account: python manage.py createsuperuser

DEMO SIGN-IN
------------
No accounts are seeded into the database. Register these accounts through
/accounts/signup/ before a demonstration, choosing the role shown:
Reader: reader_demo / LibraryDemo1A / reader_demo@example.test (role User)
Librarian: admin_demo / LibraryDemo1A / admin_demo@example.test (role Admin)
These are sample credentials for local coursework demonstrations only.

DATA MODEL
----------
accounts.User extends Django AbstractUser and adds role (User or Admin).
Public signup never grants is_staff or is_superuser. library.Book has title,
author, category, description, status, borrowed_by and borrow_date. Category
has six choices; status is Available or Borrowed. borrowed_by is a nullable
foreign key to the configured user model with on_delete=SET_NULL, so deleting
a user does not delete books. Borrowing stores the borrower and timestamp;
returning clears both values and marks the book Available.

URLS
----
/                         Home
/accounts/signup/         Register
/accounts/availability/   Browser feedback for signup username/email availability (GET)
/accounts/login/          Login
/accounts/logout/         Logout (POST only)
/books/                   Catalogue and combined GET search
/books/<id>/              Book details
/books/<id>/borrow/       Borrow (POST, signed-in user)
/books/<id>/return/       Return (POST, current borrower)
/my-books/                Current user's borrowed books
/manage/books/            Book management (Admin role)
/manage/books/add/        Add book (Admin role)
/manage/books/<id>/edit/  Edit book (Admin role)
/manage/books/<id>/delete/ Confirm/delete book (Admin role, POST deletion)
/admin/                   Django administration (Django staff account)

VALIDATION AND SECURITY
-----------------------
Browser-side form validation is in static/js/form-validation.js and uses
native required, type, length and pattern checks plus whitespace and password
confirmation feedback. Django repeats validation on the server. Usernames are
3-20 letters/digits/underscores and unique ignoring case. Email is required,
valid and unique ignoring case. Passwords require 8 characters including an
uppercase letter, lowercase letter and digit. Book title is 2-100 characters;
author permits letters, spaces, dots and hyphens; description is 20-500
characters. Categories are restricted to model choices. Status and borrower
are not editable in the book form and new books start Available.

All mutations use POST forms with CSRF tokens. Borrow uses a conditional
database update to avoid double borrowing. Only the current borrower can
return a book; borrowed books cannot be deleted. JavaScript does not store
application data or decide access; Django handles sessions, authorization,
validation, and database persistence. Sessions use the database backend and
expire after 30 minutes of inactivity.

STATIC FILES AND TESTS
----------------------
Templates are in templates/ and share base.html and _navbar.html. CSS is in
static/css/ and client-side validation is in static/js/. Run
python manage.py check and python manage.py test to verify the application.
