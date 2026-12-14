// Search, filter and "show more" for the funding browse tables. Tables are complete without JavaScript.
(function () {
  "use strict";
  var STEP = 100;
  document.querySelectorAll("[data-fd-filter]").forEach(function (box) {
    var table = document.getElementById(box.getAttribute("data-fd-filter"));
    if (!table) return;
    var rows = Array.prototype.slice.call(table.tBodies[0].rows);
    var text = rows.map(function (r) { return r.textContent.toLowerCase(); });
    var search = box.querySelector("[data-fd-search]");
    var select = box.querySelector("[data-fd-select]");
    var count = box.querySelector("[data-fd-count]");
    var column = select ? Number(select.getAttribute("data-fd-select")) : -1;
    var limit = STEP;
    var more = document.createElement("button");
    more.type = "button";
    more.className = "fd-more";
    table.parentNode.insertAdjacentElement("afterend", more);
    function apply() {
      var q = search.value.trim().toLowerCase();
      var pick = select ? select.value : "";
      var matched = 0;
      rows.forEach(function (row, i) {
        var ok = (!q || text[i].indexOf(q) !== -1) && (!pick || row.cells[column].textContent === pick);
        if (ok) matched += 1;
        row.hidden = !ok || matched > limit;
      });
      count.textContent = "Showing " + Math.min(matched, limit).toLocaleString("en-IE") + " of " + matched.toLocaleString("en-IE") + (matched === rows.length ? "" : " matching") + " rows";
      more.hidden = matched <= limit;
      more.textContent = "Show " + Math.min(STEP, matched - limit) + " more";
    }
    function reset() { limit = STEP; apply(); }
    search.addEventListener("input", reset);
    if (select) select.addEventListener("change", reset);
    more.addEventListener("click", function () { limit += STEP; apply(); });
    apply();
  });
})();
