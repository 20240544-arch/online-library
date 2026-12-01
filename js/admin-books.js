(function () {
  'use strict';

  const session = requireRole('admin');
  if (!session) return;

  const tbody = document.getElementById('books-tbody');
  const table = document.getElementById('books-table');
  const emptyState = document.getElementById('books-empty');
  const messageEl = document.getElementById('admin-message');

  function getBorrowerName(book) {
    if (book.status !== 'Borrowed') {
      return '-';
    }
    const user = getById(TABLES.USERS, book.borrowedBy);
    return user ? user.username : 'Unknown';
  }

  function createBookRow(book) {
    const tr = createEl('tr');
    tr.appendChild(createEl('td', 'ID-' + book.id));
    tr.appendChild(createEl('td', book.title));
    tr.appendChild(createEl('td', book.author));
    tr.appendChild(createEl('td', book.category));

    const statusTd = createEl('td');
    const badgeClass = book.status === 'Available' ? 'badge badge-available' : 'badge badge-borrowed';
    statusTd.appendChild(createEl('span', book.status, badgeClass));
    tr.appendChild(statusTd);

    tr.appendChild(createEl('td', getBorrowerName(book)));

    const actionTd = createEl('td');
    const editLink = createEl('a', 'Edit', 'edit-btn');
    editLink.href = 'add-edit-book.html?id=' + encodeURIComponent(book.id);
    actionTd.appendChild(editLink);

    const deleteBtn = createEl('button', 'Delete', 'delete-btn');
    deleteBtn.type = 'button';
    actionTd.appendChild(deleteBtn);
    tr.appendChild(actionTd);

    deleteBtn.addEventListener('click', function () {
      if (!hasRole('admin')) {
        window.location.replace('login.html');
        return;
      }

      // Re-fetch latest book state from storage at click time
      const latestBook = getById(TABLES.BOOKS, book.id);
      if (!latestBook) {
        showMessage(messageEl, 'This book no longer exists.', 'error');
        renderBooks();
        return;
      }

      if (latestBook.status === 'Borrowed') {
        showMessage(messageEl, 'You cannot delete a borrowed book.', 'error');
        return;
      }

      const confirmed = confirm(
        'Delete the book "' + latestBook.title + '"? This data will be deleted permanently and this action cannot be undone.'
      );
      if (!confirmed) return;

      remove(TABLES.BOOKS, latestBook.id);
      renderBooks();
      showMessage(messageEl, '"' + latestBook.title + '" was removed successfully.', 'success');
    });

    return tr;
  }

  function renderBooks() {
    const books = getAll(TABLES.BOOKS);
    tbody.textContent = '';

    if (books.length === 0) {
      table.hidden = true;
      emptyState.hidden = false;
      return;
    }

    table.hidden = false;
    emptyState.hidden = true;
    books.forEach(function (book) {
      tbody.appendChild(createBookRow(book));
    });
  }

  renderBooks();
})();