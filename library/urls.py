from django.urls import path
from . import views

app_name = 'library'

urlpatterns = [
    path(
        'books/<int:book_id>/borrow/',
        views.borrow_book,
        name='borrow_book'
    ),
    path(
        'books/<int:book_id>/return/',
        views.return_book,
        name='return_book'
    ),
    path(
        'my-books/',
        views.my_borrowed_books,
        name='my_borrowed_books'
    ),
]