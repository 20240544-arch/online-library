import re

from django import forms

from .models import Book


class SearchForm(forms.Form):
    title = forms.CharField(required=False, max_length=100, label='Book Title',
                            widget=forms.TextInput(attrs={'placeholder': 'Search by title'}))
    author = forms.CharField(required=False, max_length=100, label='Author',
                             widget=forms.TextInput(attrs={'placeholder': 'Search by author'}))
    category = forms.ChoiceField(required=False, label='Category',
                                 choices=[('', 'All Categories')] + list(Book.Category.choices))


class BookModelForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ('title', 'author', 'category', 'description')
        widgets = {
            'title': forms.TextInput(attrs={'minlength': 2, 'maxlength': 100}),
            'author': forms.TextInput(attrs={'maxlength': 100}),
            'description': forms.Textarea(attrs={'minlength': 20, 'maxlength': 500, 'rows': 5}),
        }

    def clean_title(self):
        value = self.cleaned_data['title'].strip()
        if not 2 <= len(value) <= 100:
            raise forms.ValidationError('Title must be between 2 and 100 characters.')
        return value

    def clean_author(self):
        value = self.cleaned_data['author'].strip()
        if not value or not re.fullmatch(r'[A-Za-z .-]+', value):
            raise forms.ValidationError('Use letters, spaces, dots and hyphens only.')
        return value

    def clean_description(self):
        value = self.cleaned_data['description'].strip()
        if not 20 <= len(value) <= 500:
            raise forms.ValidationError('Description must be between 20 and 500 characters.')
        return value
