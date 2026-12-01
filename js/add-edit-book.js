(function () {
  'use strict';

  const session = requireRole('admin');
  if (!session) return;

  const form = document.getElementById('book-form');
  const messageEl = document.getElementById('form-message');
  const headingEl = document.getElementById('page-heading');

  const bookIdInput = document.getElementById('book-id');
  const titleInput = document.getElementById('title');
  const authorInput = document.getElementById('author');
  const categorySelect = document.getElementById('category');
  const descriptionInput = document.getElementById('description');

  // JavaScript layer validation: reject whitespace-only values via setCustomValidity
  const runners = [
    watchField(titleInput, [blankCheck]),
    watchField(authorInput, [blankCheck]),
    watchField(descriptionInput, [blankCheck])
  ];

  categorySelect.addEventListener('blur', function () {
    categorySelect.classList.add('touched');
  });

  const params = new URLSearchParams(window.location.search);
  const editId = params.get('id');

  if (editId) {
    const existingBook = getById(TABLES.BOOKS, editId);
    if (!existingBook) {
      showMessage(messageEl, 'Book not found.', 'error');
      form.hidden = true;
      return;
    }

    headingEl.textContent = 'Edit Book';
    bookIdInput.value = 'ID-' + existingBook.id;
    titleInput.value = existingBook.title;
    authorInput.value = existingBook.author;
    categorySelect.value = existingBook.category;
    descriptionInput.value = existingBook.description;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    hideMessage(messageEl);
    form.classList.add('was-submitted');

    if (!hasRole('admin')) {
      window.location.replace('login.html');
      return;
    }

    runners.forEach(function (run) { run(); });
    if (!form.checkValidity()) {
      form.reportValidity();
      return;
    }

    const title = trimValue(titleInput.value);
    const author = trimValue(authorInput.value);
    const category = categorySelect.value;
    const description = trimValue(descriptionInput.value);

    let savedBook;
    if (editId) {
      // Admin edits text fields only; status, borrowedBy and borrowDate stay untouched
      savedBook = update(TABLES.BOOKS, editId, {
        title: title,
        author: author,
        category: category,
        description: description
      });
    } else {
      // Every new book starts as Available
      savedBook = insert(TABLES.BOOKS, {
        title: title,
        author: author,
        category: category,
        description: description,
        status: 'Available',
        borrowedBy: null,
        borrowDate: null
      });
    }

    if (!savedBook) {
      showMessage(messageEl, 'Could not save the book.', 'error');
      return;
    }

    window.location.href = 'admin-books.html';
  });
})();