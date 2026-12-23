from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import User
from .forms import BookModelForm, SearchForm
from .models import Book


def admin_required(view):
    """Restrict project book management to authenticated Admin-role accounts."""
    @wraps(view)
    @login_required
    def wrapped(request, *args, **kwargs):
        if request.user.role != User.Role.ADMIN:
            messages.error(request, 'You do not have permission to manage books.')
            return redirect('library:book_list')
        return view(request, *args, **kwargs)
    return wrapped


def home(request):
    return render(request, 'home.html', {'book_count': Book.objects.count()})


@login_required
def book_list(request):
    form = SearchForm(request.GET or None)
    books = Book.objects.all().order_by('title')
    searching = False
    if form.is_valid():
        title, author, category = (form.cleaned_data[key] for key in ('title', 'author', 'category'))
        if title:
            books = books.filter(title__icontains=title)
        if author:
            books = books.filter(author__icontains=author)
        if category:
            books = books.filter(category=category)
        searching = bool(title or author or category)
    return render(request, 'library/book_list.html', {
        'form': form, 'books': books, 'result_count': books.count(),
        'total_count': Book.objects.count(), 'searching': searching,
    })


@login_required
def book_detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    return render(request, 'library/book_detail.html', {
        'book': book,
        'can_borrow': book.status == Book.Status.AVAILABLE,
        'can_return': book.status == Book.Status.BORROWED and book.borrowed_by_id == request.user.id,
    })


@require_POST
@login_required
def borrow_book(request, book_id):
    with transaction.atomic():
        updated = Book.objects.filter(
            pk=book_id, status=Book.Status.AVAILABLE, borrowed_by__isnull=True,
        ).update(status=Book.Status.BORROWED, borrowed_by=request.user, borrow_date=timezone.now())
    if updated:
        messages.success(request, 'Book borrowed successfully.')
    else:
        messages.error(request, 'This book is no longer available.')
    return redirect('library:book_detail', book_id=book_id)


@require_POST
@login_required
def return_book(request, book_id):
    updated = Book.objects.filter(
        pk=book_id, status=Book.Status.BORROWED, borrowed_by=request.user,
    ).update(status=Book.Status.AVAILABLE, borrowed_by=None, borrow_date=None)
    if updated:
        messages.success(request, 'Book returned successfully.')
    else:
        messages.error(request, 'You can only return a book that you borrowed.')
    return redirect('library:my_borrowed_books')


@login_required
def my_borrowed_books(request):
    books = Book.objects.filter(borrowed_by=request.user, status=Book.Status.BORROWED).order_by('-borrow_date')
    return render(request, 'library/my_books.html', {'books': books})


@admin_required
def admin_book_list(request):
    books = Book.objects.select_related('borrowed_by').order_by('title')
    return render(request, 'library/admin_book_list.html', {'books': books})


@admin_required
def book_create(request):
    form = BookModelForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        book = form.save()
        messages.success(request, 'Book added successfully.')
        return redirect('library:admin_book_list')
    return render(request, 'library/book_form.html', {'form': form, 'page_title': 'Add Book'})


@admin_required
def book_update(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    form = BookModelForm(request.POST or None, instance=book)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Book updated successfully.')
        return redirect('library:admin_book_list')
    return render(request, 'library/book_form.html', {'form': form, 'page_title': 'Edit Book', 'book': book})


@admin_required
def book_delete(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    if request.method == 'POST':
        if book.status == Book.Status.BORROWED:
            messages.error(request, 'Borrowed books cannot be deleted. Return the book first.')
            return redirect('library:admin_book_list')
        book.delete()
        messages.success(request, 'Book deleted permanently.')
        return redirect('library:admin_book_list')
    return render(request, 'library/book_confirm_delete.html', {'book': book})
