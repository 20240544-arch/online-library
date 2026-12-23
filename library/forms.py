from django import forms
from django.core.validators import RegexValidator

from .models import Book


class SearchForm(forms.Form):
    title = forms.CharField(
        required=False,
        max_length=100,
        label='Book Title',
        widget=forms.TextInput(attrs={'placeholder': 'Search by title'}),
    )
    author = forms.CharField(
        required=False,
        max_length=100,
        label='Author',
        widget=forms.TextInput(attrs={'placeholder': 'Search by author'}),
    )
    category = forms.ChoiceField(
        required=False,
        label='Category',
        choices=[('', 'All Categories')] + Book.Category.choices,
    )

class BookForm(forms.ModelForm):
    title = forms.CharField(
        min_length=2,
        max_length=100,
        required=True,
        label='Book Title',
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter book title',
        }),
    )
    author = forms.CharField(
        max_length=100,
        required=True,
        label='Author',
        validators=[
            RegexValidator(
                regex=r'^[A-Za-z .-]+$',
                message='Letters, spaces, dots and hyphens only.',
            )
        ],
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter author name',
            'pattern': r'[A-Za-z .-]+',
            'title': 'Letters, spaces, dots and hyphens only',
        }),
    )
    category = forms.ChoiceField(
        required=True,
        label='Category',
        choices=[('', 'Select Category')] + list(Book.Category.choices),
    )
    description = forms.CharField(
        min_length=20,
        max_length=500,
        required=True,
        label='Description',
        widget=forms.Textarea(attrs={
            'placeholder': 'Enter book description (at least 20 characters)',
            'rows': 4,
        }),
    )

    class Meta:
        model = Book
        fields = ['title', 'author', 'category', 'description']
