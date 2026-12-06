(function () {
  'use strict';
  const KEY = 'compound_club_preference_v1';
  const HIDE_MS = 14 * 24 * 60 * 60 * 1000;

  function suppressed(value, now) {
    if (value === 'signup-requested') return true;
    return /^\d+$/.test(value || '') && Number(value) > now;
  }

  function delayForVisit(path, referrer, origin) {
    if (/^\/(?:club|privacy|cookies|contact|disclaimer|editorial-policy|solar-installer-portal)(?:\/|$)/i.test(path)) return null;
    let internal = false;
    try {
      const previous = new URL(referrer);
      internal = previous.origin === origin &&
        previous.pathname.replace(/\/$/, '') !== path.replace(/\/$/, '');
    } catch (_) {}
    if (!internal) return 45;
    return /^\/(?:wealth|finance|pia[^/]*|stocks|tools|news|wheres-my-money)(?:\/|$)/i.test(path) ? 10 : 20;
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { suppressed, delayForVisit, HIDE_MS };
    return;
  }
  const popup = document.querySelector('[data-club-popup]');
  if (!popup || popup.dataset.bound) return;
  popup.dataset.bound = '1';
  const delay = delayForVisit(location.pathname, document.referrer, location.origin);
  const topic = popup.querySelector('[data-club-native]')?.dataset.clubTopic || 'general';
  if (delay === null) return;

  function preference() {
    try { return localStorage.getItem(KEY); } catch (_) { return null; }
  }
  function track(name, parameters) {
    try {
      if (localStorage.getItem('compound_analytics_consent') === 'granted' &&
          typeof window.gtag === 'function') window.gtag('event', name, parameters);
    } catch (_) {}
  }
  function hide() { popup.hidden = true; }
  function dismiss() {
    if (popup.hidden) return;
    if (preference() !== 'signup-requested') {
      // Only write this preference after an explicit "hide for 14 days" action.
      try { localStorage.setItem(KEY, String(Date.now() + HIDE_MS)); } catch (_) {}
    }
    const hadFocus = popup.contains(document.activeElement);
    hide();
    if (hadFocus && priorFocus && priorFocus !== document.body && priorFocus.isConnected &&
        priorFocus.getClientRects().length) priorFocus.focus({ preventScroll: true });
    track('club_popup_dismiss', { club_placement: 'popup', club_topic: topic });
  }
  if (suppressed(preference(), Date.now())) return;
  let elapsed = 0, priorFocus = null, stopped = false;
  let timer;
  popup.querySelectorAll('[data-club-dismiss]').forEach(button => button.addEventListener('click', dismiss));
  document.addEventListener('keydown', event => {
    if (!event.defaultPrevented && event.key === 'Escape' && !document.querySelector('dialog[open], [aria-modal="true"]')) dismiss();
  });
  document.addEventListener('compound:club-signup-accepted', event => {
    stopped = true;
    clearInterval(timer);
    // Keep the popup confirmation message visible for a successful popup request.
    if (!event.detail || event.detail.placement !== 'popup') hide();
  });
  window.addEventListener('storage', event => {
    if (event.key === KEY && suppressed(event.newValue, Date.now())) {
      stopped = true;
      clearInterval(timer);
      hide();
    }
  });

  function tick() {
    if (stopped || document.visibilityState !== 'visible') return;
    if (suppressed(preference(), Date.now())) {
      stopped = true;
      clearInterval(timer);
      return;
    }
    elapsed += 1;
    if (elapsed < delay) return;
    const privacy = document.querySelector('[data-privacy-banner]');
    const active = document.activeElement;
    if ((privacy && !privacy.hidden) ||
        document.querySelector('dialog[open], [aria-modal="true"]') ||
        (active && active.matches('input, textarea, select, button, [contenteditable]') &&
         active.getClientRects().length)) return;
    // Do not cover an existing signup while the reader is viewing it.
    const inlineVisible = Array.from(document.querySelectorAll('[data-club-native]')).some(form => {
      if (popup.contains(form)) return false;
      const rect = form.getBoundingClientRect();
      return rect.height > 0 && rect.top < window.innerHeight && rect.bottom > 0;
    });
    if (inlineVisible) return;
    stopped = true;
    clearInterval(timer);
    priorFocus = active;
    popup.hidden = false;
    track('club_popup_view', { club_placement: 'popup', club_topic: topic, club_trigger: delay === 45 ? 'first_page_engaged' : 'internal_navigation' });
  }
  timer = setInterval(tick, 1000);
})();
