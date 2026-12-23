
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import User
from .forms import BookForm, SearchForm
from .models import Book


@require_POST
def borrow_book(request, book_id):

    if not request.user.is_authenticated:
        return JsonResponse({
            'success': False,
            'message': 'You must login first.'
        }, status=401)

    with transaction.atomic():
        updated = Book.objects.filter(
            id=book_id,
            status=Book.Status.AVAILABLE,
            borrowed_by__isnull=True
        ).update(
            status=Book.Status.BORROWED,
            borrowed_by=request.user,
            borrow_date=timezone.now()
        )

    if updated == 1:
        return JsonResponse({
            'success': True,
            'message': 'Book borrowed successfully!'
        })

    return JsonResponse({
        'success': False,
        'message': 'Book is not available.'
    }, status=409)


@require_POST
def return_book(request, book_id):

    if not request.user.is_authenticated:
        return JsonResponse({
            'success': False,
            'message': 'You must login first.'
        }, status=401)

    with transaction.atomic():
        updated = Book.objects.filter(
            id=book_id,
            status=Book.Status.BORROWED,
            borrowed_by=request.user
        ).update(
            status=Book.Status.AVAILABLE,
            borrowed_by=None,
            borrow_date=None
        )

    if updated == 1:
        return JsonResponse({
            'success': True,
            'message': 'Book returned successfully!'
        })

    return JsonResponse({
        'success': False,
        'message': 'You cannot return this book.'
    }, status=403)


@login_required
def my_borrowed_books(request):
    books = Book.objects.filter(
        borrowed_by=request.user,
        status=Book.Status.BORROWED
    ).order_by('-borrow_date')

    return render(request, 'library/my_books.html', {
        'books': books
    })




@login_required
def book_list(request):
    form = SearchForm(request.GET or None)
    books = Book.objects.all().order_by('title')
    searching = False

    if form.is_valid():
        title = form.cleaned_data['title']
        author = form.cleaned_data['author']
        category = form.cleaned_data['category']

        if title:
            books = books.filter(title__icontains=title)
        if author:
            books = books.filter(author__icontains=author)
        if category:
            books = books.filter(category=category)

        searching = bool(title or author or category)

    return render(request, 'library/book_list.html', {
        'form': form,
        'books': books,
        'result_count': books.count(),
        'total_count': Book.objects.count(),
        'searching': searching,
    })


@login_required
def book_detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id)

    return render(request, 'library/book_detail.html', {
        'book': book,
        'can_borrow': book.status == Book.Status.AVAILABLE,
        'can_return': (
            book.status == Book.Status.BORROWED
            and book.borrowed_by_id == request.user.id
        ),
    })

# Person 5: admin book management (CRUD)


def admin_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.role != User.Role.ADMIN:
            messages.error(request, 'Only admins can access this page.')
            return redirect('library:book_list')
        return view_func(request, *args, **kwargs)

    return wrapper


@admin_required
def admin_book_list(request):
    books = Book.objects.all().order_by('id')
    return render(request, 'library/admin_book_list.html', {
        'books': books,
    })


@admin_required
def book_create(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.status = Book.Status.AVAILABLE
            book.borrowed_by = None
            book.borrow_date = None
            book.save()
            messages.success(request, f'"{book.title}" was added successfully.')
            return redirect('library:admin_book_list')
    else:
        form = BookForm()

    return render(request, 'library/book_form.html', {
        'form': form,
        'is_edit': False,
    })


@admin_required
def book_edit(request, book_id):
    book = get_object_or_404(Book, pk=book_id)

    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            book = form.save()
            messages.success(request, f'"{book.title}" was updated successfully.')
            return redirect('library:admin_book_list')
    else:
        form = BookForm(instance=book)

    return render(request, 'library/book_form.html', {
        'form': form,
        'book': book,
        'is_edit': True,
    })


@admin_required
def book_delete(request, book_id):
    book = get_object_or_404(Book, pk=book_id)

    if book.status == Book.Status.BORROWED:
        messages.error(request, 'You cannot delete a borrowed book.')
        return redirect('library:admin_book_list')

    if request.method == 'POST':
        title = book.title
        deleted_count, _ = Book.objects.filter(
            pk=book_id,
            status=Book.Status.AVAILABLE,
        ).delete()

        if deleted_count == 1:
            messages.success(request, f'"{title}" was deleted successfully.')
        else:
            messages.error(
                request,
                'Could not delete the book. It may be borrowed or already removed.',
            )
        return redirect('library:admin_book_list')

    return render(request, 'library/book_confirm_delete.html', {
        'book': book,
    })
