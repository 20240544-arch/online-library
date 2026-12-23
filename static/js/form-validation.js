/* Browser-side presentation validation. Django repeats every rule on the server. */
(function () {
  'use strict';

  document.querySelectorAll('form').forEach(function (form) {
    var password = form.querySelector('[name="password1"]');
    var confirmation = form.querySelector('[name="password2"]');

    function validateField(field) {
      var value = field.value;
      var message = '';
      if (field.required && value.length && value.trim() === '') {
        message = 'This field cannot be empty or contain only spaces.';
      } else if (field === confirmation && password && value && value !== password.value) {
        message = 'Passwords do not match.';
      } else if (field.pattern && value && !(new RegExp('^(?:' + field.pattern + ')$')).test(value)) {
        message = field.title || 'Use the required format.';
      }
      field.setCustomValidity(message);
    }

    form.querySelectorAll('input, select, textarea').forEach(function (field) {
      field.addEventListener('input', function () { validateField(field); });
      field.addEventListener('change', function () { validateField(field); });
      field.addEventListener('blur', function () { field.classList.add('touched'); });
    });

    if (password && confirmation) {
      password.addEventListener('input', function () { validateField(confirmation); });
    }
  });
})();
