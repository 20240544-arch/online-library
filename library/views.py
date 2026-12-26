
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import User

from .forms import BookForm, SearchForm
from .models import Book

BOOKS_PER_PAGE = 12


def admin_required(view_func):
    """Restrict book management to authenticated Admin accounts."""

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role != User.Role.ADMIN:
            messages.error(
                request,
                'You do not have permission to manage books.'
            )
            return redirect('library:book_list')

        return view_func(request, *args, **kwargs)

    return wrapper


def home(request):
    return render(
        request,
        'home.html',
        {'book_count': Book.objects.count()}
    )


@login_required
def book_list(request):
    form = SearchForm(request.GET or None)

    books = Book.objects.all().order_by('title', 'pk')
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

    paginator = Paginator(books, BOOKS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))
    query_params = request.GET.copy()
    query_params.pop('page', None)

    return render(request, 'library/book_list.html', {
        'form': form,
        'books': page_obj.object_list,
        'page_obj': page_obj,
        'query_params': query_params.urlencode(),
        'result_count': paginator.count,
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


@require_POST
@login_required
def borrow_book(request, book_id):
    with transaction.atomic():
        updated = Book.objects.filter(
            pk=book_id,
            status=Book.Status.AVAILABLE,
            borrowed_by__isnull=True,
        ).update(
            status=Book.Status.BORROWED,
            borrowed_by=request.user,
            borrow_date=timezone.now(),
        )

    if updated:
        messages.success(request, 'Book borrowed successfully.')
    else:
        messages.error(request, 'This book is no longer available.')

    return redirect('library:book_detail', book_id=book_id)


@require_POST
@login_required
def return_book(request, book_id):
    updated = Book.objects.filter(
        pk=book_id,
        status=Book.Status.BORROWED,
        borrowed_by=request.user,
    ).update(
        status=Book.Status.AVAILABLE,
        borrowed_by=None,
        borrow_date=None,
    )

    if updated:
        messages.success(request, 'Book returned successfully.')
    else:
        messages.error(
            request,
            'You can only return a book that you borrowed.'
        )

    return redirect('library:my_borrowed_books')


@login_required
def my_borrowed_books(request):
    books = Book.objects.filter(
        borrowed_by=request.user,
        status=Book.Status.BORROWED,
    ).order_by('-borrow_date')

    return render(
        request,
        'library/my_books.html',
        {'books': books}
    )


# Person 5: Admin Book Management (CRUD)

@admin_required
def admin_book_list(request):
    books = Book.objects.select_related(
        'borrowed_by'
    ).order_by('title', 'pk')
    paginator = Paginator(books, BOOKS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'library/admin_book_list.html',
        {'books': page_obj.object_list, 'page_obj': page_obj}
    )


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

            messages.success(
                request,
                f'"{book.title}" was added successfully.'
            )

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

            messages.success(
                request,
                f'"{book.title}" was updated successfully.'
            )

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
        messages.error(
            request,
            'You cannot delete a borrowed book.'
        )
        return redirect('library:admin_book_list')

    if request.method == 'POST':
        deleted_count, _ = Book.objects.filter(
            pk=book_id,
            status=Book.Status.AVAILABLE,
        ).delete()

        if deleted_count > 0:
            messages.success(
                request,
                f'"{book.title}" was deleted successfully.'
            )
        else:
            messages.error(
                request,
                'Could not delete the book. It may be borrowed or already removed.'
            )

        return redirect('library:admin_book_list')

    return render(
        request,
        'library/book_confirm_delete.html',
        {'book': book}
    )
