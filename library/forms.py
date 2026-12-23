
import re

from django import forms

from .models import Book


class SearchForm(forms.Form):
    title = forms.CharField(
        required=False,
        max_length=100,
        label='Book Title',
        widget=forms.TextInput(
            attrs={'placeholder': 'Search by title'}
        ),
    )

    author = forms.CharField(
        required=False,
        max_length=100,
        label='Author',
        widget=forms.TextInput(
            attrs={'placeholder': 'Search by author'}
        ),
    )

    category = forms.ChoiceField(
        required=False,
        label='Category',
        choices=[('', 'All Categories')] + list(Book.Category.choices),
    )


class BookForm(forms.ModelForm):
    title = forms.CharField(
        min_length=2,
        max_length=100,
        required=True,
        label='Book Title',
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Enter book title',
                'minlength': 2,
                'maxlength': 100,
            }
        ),
    )

    author = forms.CharField(
        max_length=100,
        required=True,
        label='Author',
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Enter author name',
                'maxlength': 100,
                'pattern': r'[A-Za-z .-]+',
                'title': 'Letters, spaces, dots and hyphens only',
            }
        ),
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
        widget=forms.Textarea(
            attrs={
                'placeholder': 'Enter book description (at least 20 characters)',
                'minlength': 20,
                'maxlength': 500,
                'rows': 4,
            }
        ),
    )

    class Meta:
        model = Book
        fields = ['title', 'author', 'category', 'description']

    def clean_title(self):
        value = self.cleaned_data['title'].strip()

        if not 2 <= len(value) <= 100:
            raise forms.ValidationError(
                'Title must be between 2 and 100 characters.'
            )

        return value

    def clean_author(self):
        value = self.cleaned_data['author'].strip()

        if not value or not re.fullmatch(r'[A-Za-z .-]+', value):
            raise forms.ValidationError(
                'Use letters, spaces, dots and hyphens only.'
            )

        return value

    def clean_description(self):
        value = self.cleaned_data['description'].strip()

        if not 20 <= len(value) <= 500:
            raise forms.ValidationError(
                'Description must be between 20 and 500 characters.'
            )

        return value
