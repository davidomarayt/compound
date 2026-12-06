(function () {
  'use strict';
  document.querySelectorAll('[data-club-native]').forEach(function (form) {
    if (form.dataset.bound) return;
    form.dataset.bound = '1';
    const button = form.querySelector('button[type="submit"]');
    const status = form.querySelector('[data-club-status]');
    const email = form.elements.namedItem('email');
    const consent = form.elements.namedItem('consent');
    const honeypot = form.elements.namedItem('website');
    if (!button || !status || !email || !consent || !honeypot) return;

    function show(message, state) {
      status.hidden = false;
      status.dataset.state = state;
      status.textContent = message;
    }

    form.addEventListener('submit', async function (event) {
      event.preventDefault();
      if (button.disabled || !form.reportValidity()) return;
      button.disabled = true;
      form.setAttribute('aria-busy', 'true');
      show('Adding you to the list…', 'pending');

      try {
        const response = await fetch(form.action, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            email: email.value.trim(),
            consent: consent.checked,
            website: honeypot.value
          }),
          signal: typeof AbortSignal !== 'undefined' && AbortSignal.timeout
            ? AbortSignal.timeout(15000)
            : undefined
        });
        let result;
        try { result = await response.json(); } catch (_) { result = null; }
        if (!response.ok || !result || result.ok !== true) throw new Error('Newsletter signup failed');
        form.reset();
        form.classList.add('club-native--complete');
        show('Almost there — check your inbox to confirm your subscription.', 'success');
        button.textContent = 'Email sent';
        // This is an accepted signup request, not a confirmed double opt-in.
        try { localStorage.setItem('compound_club_preference_v1', 'signup-requested'); } catch (_) {}
        const placement = form.dataset.clubPlacement || 'inline';
        try {
          if (localStorage.getItem('compound_analytics_consent') === 'granted' && typeof window.gtag === 'function') {
            window.gtag('event', 'club_signup_accepted', { club_placement: placement });
          }
        } catch (_) {}
        document.dispatchEvent(new CustomEvent('compound:club-signup-accepted', { detail: { placement } }));
      } catch (_) {
        show('We could not complete your signup. Please try again.', 'error');
      } finally {
        form.removeAttribute('aria-busy');
        if (!form.classList.contains('club-native--complete')) button.disabled = false;
      }
    });
  });
})();
