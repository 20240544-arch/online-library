/*

- book-details.js - Book Details page.
- Displays book information and allows users to borrow or return books.
  */

(function () {
    'use strict';

// Check user login (guest -> login, admin -> admin home)
    var session = requireRole('user');
    if (!session) return;

// Get book ID from URL
    var params = new URLSearchParams(window.location.search);
    var bookId = params.get('id');

// Find book in storage
    var book = getById(TABLES.BOOKS, bookId);
    var main = document.querySelector('main');

// Check if book exists (Not Found state, built with textContent)
    if (!book) {
        main.textContent = '';
        var card = document.createElement('div');
        card.className = 'card';
        var notFoundTitle = document.createElement('h2');
        notFoundTitle.textContent = 'Book Not Found';
        var backLink = document.createElement('a');
        backLink.href = 'books.html';
        backLink.textContent = 'Back to Catalogue';
        card.appendChild(notFoundTitle);
        card.appendChild(backLink);
        main.appendChild(card);
        document.body.hidden = false;
        return;
    }

// Get HTML elements
    var title = document.querySelector('.details-title');
    var author = document.querySelector('.book-author');
    var category = document.querySelector('.book-category');
    var description = document.querySelector('.book-description');
    var status = document.querySelector('.badge');
    var image = document.querySelector('.cover-img');
    var button = document.querySelector('.details-actions button');

// Display book information
    var bookIdText = document.createElement('p');
    bookIdText.textContent = 'Book ID: ' + book.id;
    author.parentElement.insertBefore(bookIdText, author);

    title.textContent = book.title;
    author.textContent = 'Author: ' + book.author;
    category.textContent = 'Category: ' + book.category;
    description.textContent = book.description || 'No description available.';

// Display book image if available
    if (book.image) {
        image.src = book.image;
        image.alt = book.title + ' cover';
    } else {
        image.hidden = true;
    }

// Message after borrowing or returning
    var message = document.createElement('p');
    message.setAttribute('role', 'status');
    button.parentElement.appendChild(message);

// Display correct status and button
    function showBookStatus() {

        if (book.status === 'Available'&&
        book.borrowedBy == null) {
            status.textContent = 'Available';
            status.className = 'badge badge-available';
            button.textContent = 'Borrow This Book';
            button.disabled = false;

        } else if (
            book.status === 'Borrowed' &&
            Number(book.borrowedBy) === Number(session.id)
        ) {
            status.textContent = 'Borrowed';
            status.className = 'badge badge-borrowed';
            button.textContent = 'Return This Book';
            button.disabled = false;

        } else {
            status.textContent = 'Borrowed';
            status.className = 'badge badge-borrowed';
            button.textContent = 'Already Borrowed';
            button.disabled = true;
        }
    }

// Borrow or return book
    button.addEventListener('click', function () {

        // Permission check inside the function, not only by hiding buttons
        if (!hasRole('user')) {
            message.textContent = 'Only users can borrow or return books.';
            return;
        }

        // Check latest book data (another tab may have changed it)
        var currentBook = getById(TABLES.BOOKS, bookId);

        if (!currentBook) {
            message.textContent = 'Book not found.';
            return;
        }

        var updated = null;

        // Borrow available book
        if (
            currentBook.status === 'Available' &&
            currentBook.borrowedBy == null)
         {

            updated = update(TABLES.BOOKS, bookId, {
                status: 'Borrowed',
                borrowedBy: session.id,
                borrowDate: new Date().toISOString()
            });

            message.textContent = updated
                ? 'Book borrowed successfully!'
                : 'Could not borrow the book.';

        }

        // Return book borrowed by current user
        else if (
            currentBook.status === 'Borrowed' &&
            Number(currentBook.borrowedBy) === Number(session.id)
        ) {

            updated = update(TABLES.BOOKS, bookId, {
                status: 'Available',
                borrowedBy: null,
                borrowDate: null
            });

            message.textContent = updated
                ? 'Book returned successfully!'
                : 'Could not return the book.';

        } else {
            message.textContent = 'This book was just borrowed by another user.';
        }

        // Refresh book information
        book = getById(TABLES.BOOKS, bookId);
        showBookStatus();
    });

// Initial display
    showBookStatus();

})();
