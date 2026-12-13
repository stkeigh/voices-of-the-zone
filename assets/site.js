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

  function fmtTime(sec) {
    if (!isFinite(sec) || sec < 0) sec = 0;
    var m = Math.floor(sec / 60);
    var s = Math.floor(sec % 60);
    return m + ":" + (s < 10 ? "0" : "") + s;
  }

  function pauseOthers(exceptAudio) {
    document.querySelectorAll(".line-player audio, .mini-player audio, .sample audio").forEach(function (a) {
      if (a !== exceptAudio) {
        a.pause();
        var wrap = a.closest(".line-player");
        if (wrap) {
          wrap.classList.remove("is-playing");
          var play = wrap.querySelector(".lp-icon-play");
          var pause = wrap.querySelector(".lp-icon-pause");
          if (play) play.hidden = false;
          if (pause) pause.hidden = true;
        }
      }
    });
  }

  function initLinePlayers() {
    document.querySelectorAll(".line-player").forEach(function (wrap) {
      var audio = wrap.querySelector("audio");
      var playBtn = wrap.querySelector(".lp-play");
      var seek = wrap.querySelector(".lp-seek");
      var time = wrap.querySelector(".lp-time");
      var muteBtn = wrap.querySelector(".lp-mute");
      var vol = wrap.querySelector(".lp-vol");
      var iconPlay = wrap.querySelector(".lp-icon-play");
      var iconPause = wrap.querySelector(".lp-icon-pause");
      if (!audio || !playBtn || !seek || !time) return;

      function syncIcons() {
        var playing = !audio.paused && !audio.ended;
        wrap.classList.toggle("is-playing", playing);
        if (iconPlay) iconPlay.hidden = playing;
        if (iconPause) iconPause.hidden = !playing;
      }

      function syncTime() {
        var cur = audio.currentTime || 0;
        var dur = audio.duration || 0;
        time.textContent = fmtTime(cur) + " / " + fmtTime(dur);
        if (dur > 0 && !seek._dragging) {
          seek.value = String(Math.round((cur / dur) * 1000));
        }
      }

      playBtn.addEventListener("click", function () {
        if (audio.paused) {
          pauseOthers(audio);
          audio.play().catch(function () {});
        } else {
          audio.pause();
        }
      });

      seek.addEventListener("pointerdown", function () {
        seek._dragging = true;
      });
      seek.addEventListener("pointerup", function () {
        seek._dragging = false;
      });
      seek.addEventListener("input", function () {
        if (!audio.duration) return;
        audio.currentTime = (Number(seek.value) / 1000) * audio.duration;
        syncTime();
      });

      if (vol) {
        vol.addEventListener("input", function () {
          audio.volume = Number(vol.value);
          if (audio.volume > 0) audio.muted = false;
        });
      }
      if (muteBtn) {
        muteBtn.addEventListener("click", function () {
          audio.muted = !audio.muted;
          muteBtn.setAttribute("aria-pressed", audio.muted ? "true" : "false");
        });
      }

      audio.addEventListener("play", function () {
        pauseOthers(audio);
        syncIcons();
      });
      audio.addEventListener("pause", syncIcons);
      audio.addEventListener("ended", function () {
        syncIcons();
        seek.value = "0";
        syncTime();
      });
      audio.addEventListener("timeupdate", syncTime);
      audio.addEventListener("loadedmetadata", syncTime);
    });
  }

  ready(function () {
    filterRoster();
    lineTabs();
    initLinePlayers();
  });
})();
