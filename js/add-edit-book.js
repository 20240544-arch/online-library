(function () {
  'use strict';
const session = requireRole('admin');
if (!session) return;

const form = document.getElementById('book-form');
const messageEl = document.getElementById('form-message');

  const bookIdInput = document.getElementById('book-id');
  const titleInput = document.getElementById('title');
  const authorInput = document.getElementById('author');
  const categorySelect = document.getElementById('category');
  const descriptionInput = document.getElementById('description');
  const availabilitySelect = document.getElementById('availability');

  const params= new URLSearchParams(window.location.search);
  const editId=params.get('id');
  if(editId)
  {
    const existingBook=getById(TABLES.BOOKS,editId);
    if(!existingBook) 
        {
            showMessage(messageEl,"Book not found !",'error');
            form.hidden=true;
            return;
        }
    bookIdInput.value='ID-'+existingBook.id;
    titleInput.value=existingBook.title;
    authorInput.value=existingBook.author;
    categorySelect.value=existingBook.category;
    descriptionInput.value=existingBook.description;
    availabilitySelect.value=existingBook.status;
  }

  form.addEventListener('submit', function (e)
    {
        e.preventDefault();

        const title = titleInput.value.trim();
        const author = authorInput.value.trim();
        const category = categorySelect.value;
        const description = descriptionInput.value.trim();
        const status = availabilitySelect.value;

        if (!title || !author || !category || !description)
        {
            showMessage(messageEl, "Please fill in all required fields.", 'error');
            return;
        }

        let savedBook;
        if (editId)
        {
            const bookData = {
                title: title,
                author: author,
                category: category,
                description: description,
                status: status
            };
            savedBook = update(TABLES.BOOKS, editId, bookData);
        }
        else
        {
            const bookData = {
                title: title,
                author: author,
                category: category,
                description: description,
                status: status,
                borrowedBy: null,
                borrowDate: null
            };
            savedBook = insert(TABLES.BOOKS, bookData);
        }

        if (!savedBook)
        {
            showMessage(messageEl, "Could not save the book.", 'error');
            return;
        }

        showMessage(messageEl, "Book saved successfully.", 'success');
        window.location.href = 'admin-books.html';
    });
  
})();