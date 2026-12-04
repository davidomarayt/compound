(function () {
  'use strict';
  document.querySelectorAll('[data-club-embed]').forEach(function (container) {
    var button = container.querySelector('[data-club-open]');
    var error = container.querySelector('.club-error');
    if (!button || !error || button.dataset.bound) return;
    button.dataset.bound = '1';
    button.addEventListener('click', function () {
      if (container.dataset.loading) return;
      container.dataset.loading = '1';
      button.disabled = true;
      error.hidden = false;
      error.textContent = 'Opening the signup form…';
      var script = document.createElement('script');
      script.async = true;
      script.src = 'https://subscribe-forms.beehiiv.com/v3/loader.js';
      script.setAttribute('data-beehiiv-form', 'e8b24e2b-3340-4961-b648-19642c89c157');
      script.addEventListener('load', function () {
        button.hidden = true;
        error.hidden = true;
      });
      script.addEventListener('error', function () {
        script.remove();
        delete container.dataset.loading;
        button.disabled = false;
        error.textContent = 'The signup form could not load. Please try again or check your browser settings.';
      });
      container.appendChild(script);
    });
  });
}());
