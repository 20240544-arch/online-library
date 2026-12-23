
from django.urls import path

from . import views

app_name = 'library'

urlpatterns = [
    path('', views.home, name='home'),

    # Person 3: Catalogue and details
    path('books/', views.book_list, name='book_list'),
    path('books/<int:book_id>/', views.book_detail, name='book_detail'),

    # Person 4: Borrow, return, my books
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

    # Person 5: Admin book management (CRUD)
    path(
        'manage/books/',
        views.admin_book_list,
        name='admin_book_list'
    ),
    path(
        'manage/books/new/',
        views.book_create,
        name='book_create'
    ),
    path(
        'manage/books/<int:book_id>/edit/',
        views.book_edit,
        name='book_edit'
    ),
    path(
        'manage/books/<int:book_id>/delete/',
        views.book_delete,
        name='book_delete'
    ),
]
