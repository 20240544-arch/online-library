from django import forms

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
