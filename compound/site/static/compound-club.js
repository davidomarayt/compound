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

    if (window.compoundClubAdFree === true) {
      form.classList.add('club-native--complete', 'club-native--member');
      button.disabled = true;
      show('You’re enjoying Compound.ie ad-free on this browser.', 'success');
      return;
    }

    form.addEventListener('submit', async function (event) {
      event.preventDefault();
      if (button.disabled || !form.reportValidity()) return;
      button.disabled = true;
      form.setAttribute('aria-busy', 'true');
      show('Adding you to the list…', 'pending');

      const placement = form.dataset.clubPlacement || 'inline';
      const topic = form.dataset.clubTopic || 'general';
      try {
        const response = await fetch(form.action, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            email: email.value.trim(),
            consent: consent.checked,
            website: honeypot.value,
            placement: placement,
            topic: topic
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
        // The endpoint may still return the old response during a rolling release.
        const active = result.subscription_status === 'active';
        show(active ? 'You’re in! Welcome to The Compound Club.' :
          result.subscription_status === 'validating' ? 'Your signup has been received. Welcome to The Compound Club!' :
          result.subscription_status === 'pending' || !result.subscription_status ?
          'Signup received. Check your inbox for any confirmation instructions.' :
          'Your signup has been received.', 'success');
        button.textContent = active ? 'Joined' : 'Signup received';
        // Count accepted requests separately from the provider's active status.
        let preferenceSaved = false;
        try {
          localStorage.setItem('compound_club_preference_v1', 'signup-requested');
          preferenceSaved = localStorage.getItem('compound_club_preference_v1') === 'signup-requested';
        } catch (_) {}
        try {
          if (localStorage.getItem('compound_analytics_consent') === 'granted' && typeof window.gtag === 'function') {
            window.gtag('event', 'club_signup_accepted', { club_placement: placement, club_topic: topic, club_subscription_status: result.subscription_status || 'unknown' });
          }
        } catch (_) {}
        document.dispatchEvent(new CustomEvent('compound:club-signup-accepted', { detail: { placement } }));
        // Reload the same page, so no already-running AdSense code survives the switch.
        if (window.compoundClubAdFreeEnabled === true && preferenceSaved) {
          show('Welcome to the Club! Switching to ad-free browsing…', 'success');
          location.reload();
        } else if (window.compoundClubAdFreeEnabled === true) {
          show('Signup received. Enable browser storage to remember your ad-free preference.', 'success');
        }
      } catch (_) {
        show('We could not complete your signup. Please try again.', 'error');
      } finally {
        form.removeAttribute('aria-busy');
        if (!form.classList.contains('club-native--complete')) button.disabled = false;
      }
    });
  });
})();
