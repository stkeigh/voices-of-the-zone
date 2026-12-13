/**
 * Voices of the Zone — light progressive enhancement.
 * Filter roster, tab line lists, announce counts (HCI: feedback + recognition).
 */
(function () {
  "use strict";

  function ready(fn) {
    if (document.readyState !== "loading") fn();
    else document.addEventListener("DOMContentLoaded", fn);
  }

  function filterRoster() {
    var input = document.getElementById("q");
    var roster = document.getElementById("roster");
    var meta = document.getElementById("filter-meta");
    if (!input || !roster) return;
    var cards = Array.prototype.slice.call(roster.querySelectorAll(".char-card"));

    function apply() {
      var q = (input.value || "").trim().toLowerCase();
      var shown = 0;
      cards.forEach(function (el) {
        var name = (el.getAttribute("data-name") || "").toLowerCase();
        var match = !q || name.indexOf(q) >= 0;
        el.hidden = !match;
        if (match) shown += 1;
      });
      if (meta) {
        meta.textContent = shown + " of " + cards.length + " characters";
      }
    }

    // Pause other mini-players when one starts (one voice at a time).
    roster.addEventListener(
      "play",
      function (e) {
        var t = e.target;
        if (!t || t.tagName !== "AUDIO") return;
        roster.querySelectorAll("audio").forEach(function (a) {
          if (a !== t) a.pause();
        });
      },
      true
    );

    input.addEventListener("input", apply);
    apply();
  }

  function lineTabs() {
    var tabs = document.getElementById("line-tabs");
    var table = document.getElementById("line-table");
    if (!tabs || !table) return;
    var rows = Array.prototype.slice.call(table.querySelectorAll("tbody tr"));
    var buttons = Array.prototype.slice.call(tabs.querySelectorAll("[data-filter]"));

    function apply(filter) {
      var shown = 0;
      rows.forEach(function (tr) {
        var status = tr.classList.contains("ready")
          ? "ready"
          : tr.classList.contains("pending")
            ? "pending"
            : tr.classList.contains("keep_uk")
              ? "keep_uk"
              : "all";
        var match = filter === "all" || status === filter;
        tr.hidden = !match;
        if (match) shown += 1;
      });
      buttons.forEach(function (btn) {
        var on = btn.getAttribute("data-filter") === filter;
        btn.setAttribute("aria-selected", on ? "true" : "false");
      });
      var live = document.getElementById("line-count");
      if (live) live.textContent = shown + " lines shown";
    }

    tabs.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-filter]");
      if (!btn) return;
      apply(btn.getAttribute("data-filter"));
    });

    // Default: ready for review — reviewer's primary task (goal focus).
    apply("ready");
  }

  ready(function () {
    filterRoster();
    lineTabs();
  });
})();
