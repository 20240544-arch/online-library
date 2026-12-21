from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST
from django.db import transaction
from django.utils import timezone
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
from django.contrib.auth.decorators import login_required


@login_required
def my_borrowed_books(request):
    books = Book.objects.filter(
        borrowed_by=request.user,
        status=Book.Status.BORROWED
    ).order_by('-borrow_date')

    return render(request, 'library/my_books.html', {
        'books': books
    })