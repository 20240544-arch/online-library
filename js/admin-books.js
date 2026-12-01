(function()
{
 'use strict';
 const session=requireRole('admin');
 if(!session){return;}

 const tbody=document.getElementById('books-tbody');
 const table=document.getElementById('books-table');
 const emptyState=document.getElementById('books-empty');
 const messageEl=document.getElementById('admin-message');

 function getBorrowerName(book)
 {
  if(book.status !== 'Borrowed')
  {
    return "-";
  }
  const user = getById(TABLES.USERS, book.borrowedBy);
  if (user) {
    return user.username;
  }
  return 'Unknown';
 }
 function createBookRow(book)
 {
 const tr=createEl('tr');
 tr.appendChild(createEl('td','ID-'+book.id));
 tr.appendChild(createEl('td',book.title));
 tr.appendChild(createEl('td',book.author));
 tr.appendChild(createEl('td',book.category));
  const statusTd=createEl('td');
  let badgeClass='badge badge-borrowed';
  if(book.status === 'Available'){badgeClass='badge badge-available';}
  const badge=createEl('span',book.status,badgeClass);
  statusTd.appendChild(badge);
  tr.appendChild(statusTd);
  tr.appendChild(createEl('td',getBorrowerName(book)));
  const actionTd=createEl('td');
  const editLink=createEl('a','Edit','edit-btn');
  editLink.href='add-edit-book.html?id=' + encodeURIComponent(book.id);
  actionTd.appendChild(editLink);
  const deleteBtn=createEl('button','Delete','delete-btn');
  deleteBtn.type='button';
  actionTd.appendChild(deleteBtn);
  tr.appendChild(actionTd);
  deleteBtn.addEventListener('click',function()
{
 if(book.status==='Borrowed')
 {
    showMessage(messageEl,"You cannot delete a borrowed book.",'error');
    return;
 }
 const result=confirm("Are you sure you want to delete "+book.title);
 if(result===false) return;
 remove(TABLES.BOOKS,book.id);
 renderBooks();
showMessage(messageEl,'"' + book.title + '" was removed successfully.','success');
 
});
  return tr;
 }
 function renderBooks()
 {
    const books=getAll(TABLES.BOOKS);
    tbody.textContent="";
    if(books.length===0)
    {
        table.hidden=true;
        emptyState.hidden=false;
        return;
    }
    
    table.hidden=false;
    emptyState.hidden=true;
    books.forEach(function(book)
{
    tbody.appendChild(createBookRow(book));
});

 }
 renderBooks();

})();