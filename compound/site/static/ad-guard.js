/* Keeps the top of the page clean on phones. AdSense Auto ads sometimes drop an ad inside the
   site header or stack several ads in the first screen. This removes only Auto-ad containers that
   would sit in the header, directly under it, or as a second ad above the fold. Ads further down
   the page, manual ad slots and the consent controls are left alone. */
(function () {
  if (!window.MutationObserver || window.compoundClubAdFree) return;
  var small = window.matchMedia('(max-width: 820px)');
  function top(el) { return el.getBoundingClientRect().top + window.pageYOffset; }
  function check() {
    if (!small.matches) return;
    var header = document.querySelector('.site-header');
    var headerBottom = header ? top(header) + header.offsetHeight : 0;
    var fold = window.innerHeight || 700;
    var kept = 0;
    var nodes = document.querySelectorAll('.google-auto-placed');
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i], y = top(el);
      if (y > fold + 200) break;
      var inHeader = header && header.contains(el);
      var underHeader = y < headerBottom + 320;
      if (inHeader || underHeader || kept >= 1) { el.parentNode.removeChild(el); continue; }
      kept++;
    }
  }
  var timer;
  new MutationObserver(function () { clearTimeout(timer); timer = setTimeout(check, 150); })
    .observe(document.documentElement, { childList: true, subtree: true });
})();
