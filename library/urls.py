from django.urls import path
from . import views

app_name = 'library'

urlpatterns = [
    # Person 3: catalogue and details
    path('books/', views.book_list, name='book_list'),
    path('books/<int:book_id>/', views.book_detail, name='book_detail'),

    # Person 4: borrow, return, my books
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
