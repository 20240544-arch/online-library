/* Browser-side presentation validation. Django repeats every rule on the server. */
(function () {
  'use strict';

  document.querySelectorAll('form').forEach(function (form) {
    var password = form.querySelector('[name="password1"]');
    var confirmation = form.querySelector('[name="password2"]');
    var availabilityUrl = form.dataset.availabilityUrl;
    var availabilityRequests = new WeakMap();

    function validateField(field) {
      var value = field.value;
      var message = '';
      if (field.required && value.length && value.trim() === '') {
        message = 'This field cannot be empty or contain only spaces.';
      } else if (field === confirmation && password && value && value !== password.value) {
        message = 'Passwords do not match.';
      } else if (field.pattern && value && !(new RegExp('^(?:' + field.pattern + ')$')).test(value)) {
        message = field.title || 'Use the required format.';
      } else if (field.dataset.availabilityError) {
        message = field.dataset.availabilityError;
      }
      field.setCustomValidity(message);
    }

    form.querySelectorAll('input, select, textarea').forEach(function (field) {
      field.addEventListener('input', function () {
        delete field.dataset.availabilityError;
        validateField(field);
      });
      field.addEventListener('change', function () { validateField(field); checkAvailability(field); });
      field.addEventListener('blur', function () { field.classList.add('touched'); });
      field.addEventListener('blur', function () { checkAvailability(field); });
    });

    if (password && confirmation) {
      password.addEventListener('input', function () { validateField(confirmation); });
    }

    function checkAvailability(field) {
      if (!availabilityUrl || !['username', 'email'].includes(field.name) || !field.value.trim()) return;
      var sequence = (availabilityRequests.get(field) || 0) + 1;
      availabilityRequests.set(field, sequence);
      var checkedValue = field.value.trim();
      var query = new URLSearchParams();
      query.set(field.name, checkedValue);
      fetch(availabilityUrl + '?' + query.toString(), {
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
      }).then(function (response) {
        if (!response.ok) throw new Error('Availability check failed');
        return response.json();
      }).then(function (result) {
        if (availabilityRequests.get(field) !== sequence || field.value.trim() !== checkedValue) return;
        var available = result[field.name + '_available'];
        field.dataset.availabilityError = available ? '' :
          (field.name === 'username' ? 'This username is already taken.' : 'This email is already registered.');
        if (!field.dataset.availabilityError) delete field.dataset.availabilityError;
        validateField(field);
      }).catch(function () {
        // Server-side validation remains authoritative when the check cannot run.
      });
    }
  });
})();
