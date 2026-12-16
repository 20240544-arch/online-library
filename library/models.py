from django.conf import settings
from django.db import models


class Book(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = 'Available', 'Available'
        BORROWED = 'Borrowed', 'Borrowed'

    class Category(models.TextChoices):
        FICTION = 'Fiction', 'Fiction'
        NON_FICTION = 'Non-Fiction', 'Non-Fiction'
        SCIENCE = 'Science', 'Science'
        TECHNOLOGY = 'Technology', 'Technology'
        HISTORY = 'History', 'History'
        LITERATURE = 'Literature', 'Literature'

    title = models.CharField(max_length=100)
    author = models.CharField(max_length=100)
    category = models.CharField(
        max_length=50,
        choices=Category.choices,
        default=Category.TECHNOLOGY,
    )
    description = models.TextField(max_length=500)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )
    borrowed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='borrowed_books',
    )
    borrow_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} - {self.author} ({self.status})"