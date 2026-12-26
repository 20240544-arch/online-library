from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .forms import BookForm
from .models import Book

User = get_user_model()


def book_data(**overrides):
    data = {
        'title': 'A Good Book',
        'author': 'A. Writer-Smith',
        'category': Book.Category.FICTION,
        'description': 'A sufficiently detailed book description.',
    }
    data.update(overrides)
    return data


class BookFormTests(TestCase):
    def test_valid_book_form_omits_borrowing_and_status_fields(self):
        form = BookForm(data=book_data())
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(set(form.fields), {'title', 'author', 'category', 'description'})
        book = form.save()
        self.assertEqual(book.status, Book.Status.AVAILABLE)
        self.assertIsNone(book.borrowed_by)
        self.assertIsNone(book.borrow_date)

    def test_title_and_description_lengths_are_checked(self):
        for data in (book_data(title='A'), book_data(description='Too short')):
            with self.subTest(data=data):
                self.assertFalse(BookForm(data=data).is_valid())

    def test_author_allows_only_letters_spaces_dots_and_hyphens(self):
        self.assertTrue(BookForm(data=book_data(author='Mary Jane-O.')).is_valid())
        self.assertFalse(BookForm(data=book_data(author='Mary Jane2')).is_valid())


class LibraryWorkflowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.reader = User.objects.create_user(username='reader', password='Passw0rdA', role='User')
        cls.admin = User.objects.create_user(username='librarian', password='Passw0rdA', role='Admin')
        cls.book = Book.objects.create(**book_data())

    def test_home_and_protected_catalogue(self):
        self.assertEqual(self.client.get(reverse('library:home')).status_code, 200)
        response = self.client.get(reverse('library:book_list'))
        self.assertRedirects(response, reverse('accounts:login') + '?next=' + reverse('library:book_list'))

    def test_catalogue_combines_search_filters_and_preserves_values(self):
        self.client.force_login(self.reader)
        response = self.client.get(reverse('library:book_list'), {'title': 'good', 'author': 'writer', 'category': 'Fiction'})
        self.assertContains(response, 'A Good Book')
        self.assertContains(response, 'Showing 1–1 of 1 matching book(s)')
        self.assertEqual(response.context['form']['title'].value(), 'good')

    def test_catalogue_paginates_and_preserves_search_filters(self):
        self.client.force_login(self.reader)
        for index in range(13):
            Book.objects.create(**book_data(title=f'Page Book {index:02d}'))

        url = reverse('library:book_list')
        response = self.client.get(url, {
            'title': 'Page Book', 'category': Book.Category.FICTION,
        })
        self.assertEqual(len(response.context['books']), 12)
        self.assertEqual(response.context['page_obj'].paginator.count, 13)
        self.assertContains(response, '?title=Page+Book&amp;category=Fiction&amp;page=2')

        response = self.client.get(url, {
            'title': 'Page Book', 'category': Book.Category.FICTION, 'page': '2',
        })
        self.assertEqual(len(response.context['books']), 1)
        self.assertEqual(response.context['page_obj'].start_index(), 13)

    def test_admin_book_list_paginates(self):
        self.client.force_login(self.admin)
        for index in range(12):
            Book.objects.create(**book_data(title=f'Admin Book {index:02d}'))

        url = reverse('library:admin_book_list')
        response = self.client.get(url)
        self.assertEqual(len(response.context['books']), 12)
        self.assertEqual(response.context['page_obj'].paginator.count, 13)
        self.assertContains(response, '?page=2')

        response = self.client.get(url, {'page': '2'})
        self.assertEqual(len(response.context['books']), 1)
        self.assertEqual(response.context['page_obj'].number, 2)

    def test_user_can_borrow_and_only_the_borrower_can_return(self):
        self.client.force_login(self.reader)
        response = self.client.post(reverse('library:borrow_book', args=[self.book.pk]))
        self.assertRedirects(response, reverse('library:book_detail', args=[self.book.pk]))
        self.book.refresh_from_db()
        self.assertEqual(self.book.status, Book.Status.BORROWED)
        self.assertEqual(self.book.borrowed_by, self.reader)
        self.assertIsNotNone(self.book.borrow_date)

        other = User.objects.create_user(username='other', password='Passw0rdA', role='User')
        self.client.force_login(other)
        self.client.post(reverse('library:return_book', args=[self.book.pk]))
        self.book.refresh_from_db()
        self.assertEqual(self.book.borrowed_by, self.reader)

        self.client.force_login(self.reader)
        self.client.post(reverse('library:return_book', args=[self.book.pk]))
        self.book.refresh_from_db()
        self.assertEqual(self.book.status, Book.Status.AVAILABLE)
        self.assertIsNone(self.book.borrowed_by)
        self.assertIsNone(self.book.borrow_date)

    def test_concurrent_style_borrow_attempt_does_not_replace_first_borrower(self):
        self.client.force_login(self.reader)
        self.client.post(reverse('library:borrow_book', args=[self.book.pk]))
        other = User.objects.create_user(username='other', password='Passw0rdA', role='User')
        self.client.force_login(other)
        self.client.post(reverse('library:borrow_book', args=[self.book.pk]))
        self.book.refresh_from_db()
        self.assertEqual(self.book.borrowed_by, self.reader)

    def test_only_admin_role_can_use_project_book_management(self):
        self.client.force_login(self.reader)
        response = self.client.get(reverse('library:admin_book_list'))
        self.assertRedirects(response, reverse('library:book_list'))

        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('library:admin_book_list')).status_code, 200)
        response = self.client.post(reverse('library:book_create'), book_data(title='New Book'))
        self.assertRedirects(response, reverse('library:admin_book_list'))
        created = Book.objects.get(title='New Book')
        self.assertEqual(created.status, Book.Status.AVAILABLE)

        response = self.client.post(reverse('library:book_edit', args=[created.pk]), book_data(title='Updated Book'))
        self.assertRedirects(response, reverse('library:admin_book_list'))
        created.refresh_from_db()
        self.assertEqual(created.title, 'Updated Book')

    def test_borrowed_books_cannot_be_deleted(self):
        self.client.force_login(self.admin)
        self.book.status = Book.Status.BORROWED
        self.book.borrowed_by = self.reader
        self.book.save()
        self.client.post(reverse('library:book_delete', args=[self.book.pk]))
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_available_book_delete_requires_confirmation_post(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse('library:book_delete', args=[self.book.pk]))
        self.assertContains(response, 'cannot be undone')
        self.client.post(reverse('library:book_delete', args=[self.book.pk]))
        self.assertFalse(Book.objects.filter(pk=self.book.pk).exists())
