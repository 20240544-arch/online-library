from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import SearchForm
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
