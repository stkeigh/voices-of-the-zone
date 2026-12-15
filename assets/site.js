/**
 * Voices of the Zone — light progressive enhancement.
 * Filter roster, tab line lists, sticky list chrome volume, announce counts.
 * Owner-gated ear-review (Good / Needs redo + comment) on character pages.
 */
(function () {
  "use strict";

  var VOL_KEY = "votz-list-volume";
  var MUTE_KEY = "votz-list-muted";
  var REVIEW_UNLOCK_KEY = "votz-review-unlocked";
  // SHA-256 of the owner passphrase (client gate only; private repo is the real wall).
  var REVIEW_PASS_SHA256 =
    "81f2f4c69f71e7a585dfa6963f0cd58a21def97ef3f28fe720f92bb74e8f334e";

  function ready(fn) {
    if (document.readyState !== "loading") fn();
    else document.addEventListener("DOMContentLoaded", fn);
  }

  function sha256Hex(text) {
    if (!window.crypto || !window.crypto.subtle) {
      return Promise.reject(new Error("Web Crypto unavailable"));
    }
    var data = new TextEncoder().encode(text);
    return window.crypto.subtle.digest("SHA-256", data).then(function (buf) {
      var bytes = new Uint8Array(buf);
      var hex = "";
      for (var i = 0; i < bytes.length; i++) {
        hex += bytes[i].toString(16).padStart(2, "0");
      }
      return hex;
    });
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
    var statusFilter = tabs.getAttribute("data-default-filter") || "ready";

    function rowMeta(tr) {
      var status = tr.classList.contains("ready")
        ? "ready"
        : tr.classList.contains("pending")
          ? "pending"
          : tr.classList.contains("keep_uk")
            ? "keep_uk"
            : "other";
      var verdict = (tr.getAttribute("data-verdict") || "none").toLowerCase();
      if (verdict !== "good" && verdict !== "redo") verdict = "none";
      return { status: status, verdict: verdict };
    }

    function updateTabCounts() {
      var readyQ = 0;
      var goodN = 0;
      var redoN = 0;
      var expN = 0;
      var pendingN = 0;
      var keepN = 0;
      rows.forEach(function (tr) {
        var m = rowMeta(tr);
        if (m.verdict === "good") goodN += 1;
        if (m.verdict === "redo") redoN += 1;
        if (tr.getAttribute("data-experimental") === "1") expN += 1;
        if (m.status === "ready" && m.verdict !== "good") readyQ += 1;
        if (m.status === "pending") pendingN += 1;
        if (m.status === "keep_uk") keepN += 1;
      });
      buttons.forEach(function (btn) {
        var f = btn.getAttribute("data-filter");
        if (f === "ready") btn.textContent = "Ready (" + readyQ + ")";
        else if (f === "good") btn.textContent = "Good (" + goodN + ")";
        else if (f === "experimental") btn.textContent = "Experimental (" + expN + ")";
        else if (f === "redo") btn.textContent = "Needs redo (" + redoN + ")";
        else if (f === "pending") btn.textContent = "Pending (" + pendingN + ")";
        else if (f === "keep_uk") btn.textContent = "Keep UA (" + keepN + ")";
        else if (f === "all") btn.textContent = "All (" + rows.length + ")";
      });
    }

    function rowMatches(tr) {
      var m = rowMeta(tr);
      if (statusFilter === "all") return true;
      if (statusFilter === "good") return m.verdict === "good";
      if (statusFilter === "experimental") {
        return tr.getAttribute("data-experimental") === "1";
      }
      if (statusFilter === "redo") return m.verdict === "redo";
      if (statusFilter === "ready") {
        // Synthesized queue: not yet approved. Redo stays here until fixed/approved.
        return m.status === "ready" && m.verdict !== "good";
      }
      return m.status === statusFilter;
    }

    function apply() {
      var shown = 0;
      var tbody = rows.length ? rows[0].parentNode : null;
      // When browsing Experimental, float Experimental+ rows to the top.
      if (tbody && statusFilter === "experimental") {
        var plus = [];
        var rest = [];
        rows.forEach(function (tr) {
          if (tr.getAttribute("data-experimental-plus") === "1") plus.push(tr);
          else rest.push(tr);
        });
        plus.concat(rest).forEach(function (tr) {
          tbody.appendChild(tr);
        });
        rows = Array.prototype.slice.call(
          document.querySelectorAll("#line-table tbody tr[data-sid]")
        );
      }
      rows.forEach(function (tr) {
        var match = rowMatches(tr);
        tr.hidden = !match;
        if (match) shown += 1;
      });
      buttons.forEach(function (btn) {
        var on = btn.getAttribute("data-filter") === statusFilter;
        btn.setAttribute("aria-selected", on ? "true" : "false");
      });
      updateTabCounts();
      var live = document.getElementById("line-count");
      if (live) {
        var label =
          statusFilter === "good"
            ? "marked Good (approved VotZ — kept)"
            : statusFilter === "experimental"
              ? "Experimental (Experimental+ at top)"
              : statusFilter === "redo"
                ? "Needs redo"
                : statusFilter === "ready"
                  ? "in ready queue"
                  : "shown";
        live.textContent = shown + " lines " + label;
      }
    }

    tabs.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-filter]");
      if (!btn) return;
      statusFilter = btn.getAttribute("data-filter");
      apply();
    });

    window.__votzRefreshLineFilters = apply;
    apply();
  }

  function initLineReviews() {
    var table = document.getElementById("line-table");
    var speaker = document.body.getAttribute("data-speaker");
    if (!table || !speaker) return;

    var unlockBtn = document.getElementById("review-unlock");
    var lockBtn = document.getElementById("review-lock");
    var downloadBtn = document.getElementById("review-download");
    var clearRedoBtn = document.getElementById("review-clear-redo");
    var lockState = document.getElementById("review-lock-state");
    var saveMeta = document.getElementById("review-save-meta");
    var storageKey = "votz-reviews:" + speaker;
    var unlocked = false;

    function parseSeed() {
      var el = document.getElementById("line-reviews-seed");
      if (!el) return { speaker_id: speaker, lines: {} };
      try {
        var data = JSON.parse(el.textContent || "{}");
        if (!data || typeof data !== "object") return { speaker_id: speaker, lines: {} };
        if (!data.lines || typeof data.lines !== "object") data.lines = {};
        data.speaker_id = speaker;
        return data;
      } catch (e) {
        return { speaker_id: speaker, lines: {} };
      }
    }

    function loadLocal() {
      try {
        var raw = localStorage.getItem(storageKey);
        if (!raw) return null;
        var data = JSON.parse(raw);
        if (!data || typeof data !== "object") return null;
        if (!data.lines || typeof data.lines !== "object") data.lines = {};
        return data;
      } catch (e) {
        return null;
      }
    }

    function mergeReviews(base, overlay) {
      var out = {
        speaker_id: speaker,
        updated: (overlay && overlay.updated) || (base && base.updated) || null,
        lines: {},
      };
      var srcs = [base, overlay];
      srcs.forEach(function (src) {
        if (!src || !src.lines) return;
        Object.keys(src.lines).forEach(function (sid) {
          var row = src.lines[sid];
          if (!row || typeof row !== "object") return;
          var v = (row.verdict || "").toLowerCase();
          if (v !== "good" && v !== "redo") {
            if (!row.comment) return;
            v = "";
          }
          out.lines[sid] = {
            verdict: v,
            comment: String(row.comment || ""),
            updated: row.updated || null,
          };
        });
      });
      return out;
    }

    var reviews = mergeReviews(parseSeed(), loadLocal());

    function persist() {
      reviews.updated = new Date().toISOString();
      try {
        localStorage.setItem(storageKey, JSON.stringify(reviews));
      } catch (e) {}
      if (saveMeta) {
        var n = Object.keys(reviews.lines).filter(function (sid) {
          var v = reviews.lines[sid] && reviews.lines[sid].verdict;
          return v === "good" || v === "redo";
        }).length;
        saveMeta.textContent = "Saved locally · " + n + " marked";
      }
    }

    function renderReadonly(cell, sid) {
      var ro = cell.querySelector(".review-ro");
      if (!ro) return;
      var row = reviews.lines[sid] || {};
      var v = (row.verdict || "").toLowerCase();
      var comment = row.comment || "";
      if (v !== "good" && v !== "redo" && !comment) {
        ro.innerHTML = '<span class="review-badge muted">Unmarked</span>';
        return;
      }
      var label = v === "good" ? "Good" : v === "redo" ? "Needs redo" : "Note";
      var cls = v === "good" ? "good" : v === "redo" ? "redo" : "muted";
      ro.innerHTML =
        '<span class="review-badge ' +
        cls +
        '">' +
        label +
        "</span>" +
        (comment
          ? '<p class="review-comment-ro">' +
            comment.replace(/[&<>"']/g, function (ch) {
              return (
                { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch] ||
                ch
              );
            }) +
            "</p>"
          : "");
    }

    function syncRow(tr) {
      var sid = tr.getAttribute("data-sid");
      if (!sid) return;
      var cell = tr.querySelector(".line-review");
      if (!cell) return;
      var row = reviews.lines[sid] || {};
      var v = (row.verdict || "").toLowerCase();
      if (v !== "good" && v !== "redo") v = "";
      tr.setAttribute("data-verdict", v || "none");
      var sel = cell.querySelector(".review-verdict");
      var ta = cell.querySelector(".review-comment");
      if (sel) sel.value = v;
      if (ta) ta.value = row.comment || "";
      renderReadonly(cell, sid);
      var ro = cell.querySelector(".review-ro");
      var ed = cell.querySelector(".review-edit");
      if (ro) ro.hidden = unlocked;
      if (ed) ed.hidden = !unlocked;
    }

    function setUnlocked(on) {
      unlocked = !!on;
      try {
        if (unlocked) sessionStorage.setItem(REVIEW_UNLOCK_KEY, "1");
        else sessionStorage.removeItem(REVIEW_UNLOCK_KEY);
      } catch (e) {}
      if (lockState) lockState.textContent = unlocked ? "Review unlocked" : "Review locked";
      if (unlockBtn) unlockBtn.hidden = unlocked;
      if (lockBtn) lockBtn.hidden = !unlocked;
      if (downloadBtn) downloadBtn.hidden = !unlocked;
      if (clearRedoBtn) clearRedoBtn.hidden = !unlocked;
      table.querySelectorAll("tbody tr").forEach(syncRow);
      if (window.__votzRefreshLineFilters) window.__votzRefreshLineFilters();
      syncListChromeHeights();
    }

    function readCellIntoReviews(cell) {
      var sid = cell.getAttribute("data-sid");
      if (!sid) return;
      var sel = cell.querySelector(".review-verdict");
      var ta = cell.querySelector(".review-comment");
      var verdict = sel ? (sel.value || "").toLowerCase() : "";
      var comment = ta ? String(ta.value || "").trim() : "";
      if (verdict !== "good" && verdict !== "redo") verdict = "";
      if (!verdict && !comment) {
        delete reviews.lines[sid];
      } else {
        reviews.lines[sid] = {
          verdict: verdict,
          comment: comment,
          updated: new Date().toISOString(),
        };
      }
      var tr = cell.closest("tr");
      if (tr) tr.setAttribute("data-verdict", verdict || "none");
      persist();
      if (window.__votzRefreshLineFilters) window.__votzRefreshLineFilters();
    }

    table.querySelectorAll("tbody tr").forEach(syncRow);

    table.addEventListener("change", function (e) {
      if (!unlocked) return;
      var t = e.target;
      if (!t || (!t.classList.contains("review-verdict") && !t.classList.contains("review-comment")))
        return;
      var cell = t.closest(".line-review");
      if (cell) readCellIntoReviews(cell);
    });
    table.addEventListener("input", function (e) {
      if (!unlocked) return;
      var t = e.target;
      if (!t || !t.classList.contains("review-comment")) return;
      var cell = t.closest(".line-review");
      if (cell) readCellIntoReviews(cell);
    });

    if (unlockBtn) {
      unlockBtn.addEventListener("click", function () {
        var pass = window.prompt("Review passphrase (owner only):");
        if (pass == null) return;
        sha256Hex(pass)
          .then(function (hex) {
            if (hex !== REVIEW_PASS_SHA256) {
              window.alert("Wrong passphrase — review stays locked.");
              return;
            }
            setUnlocked(true);
          })
          .catch(function () {
            window.alert("Could not unlock (browser crypto unavailable).");
          });
      });
    }
    if (lockBtn) {
      lockBtn.addEventListener("click", function () {
        setUnlocked(false);
      });
    }
    if (downloadBtn) {
      downloadBtn.addEventListener("click", function () {
        reviews.speaker_id = speaker;
        reviews.updated = new Date().toISOString();
        var blob = new Blob([JSON.stringify(reviews, null, 2)], {
          type: "application/json",
        });
        var a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = speaker + ".json";
        document.body.appendChild(a);
        a.click();
        setTimeout(function () {
          URL.revokeObjectURL(a.href);
          a.remove();
        }, 0);
        if (saveMeta) {
          saveMeta.textContent =
            "Downloaded — drop into github_listen/reviews/" + speaker + ".json then rebuild/push";
        }
      });
    }
    if (clearRedoBtn) {
      clearRedoBtn.addEventListener("click", function () {
        if (!unlocked) return;
        var cleared = 0;
        Object.keys(reviews.lines).forEach(function (sid) {
          var row = reviews.lines[sid];
          if (!row || (row.verdict || "").toLowerCase() !== "redo") return;
          delete reviews.lines[sid];
          cleared += 1;
        });
        persist();
        table.querySelectorAll("tbody tr").forEach(syncRow);
        if (window.__votzRefreshLineFilters) window.__votzRefreshLineFilters();
        if (saveMeta) {
          saveMeta.textContent =
            cleared > 0
              ? "Cleared " +
                cleared +
                " Needs redo mark" +
                (cleared === 1 ? "" : "s") +
                " (+ comments). Good kept."
              : "No Needs redo marks to clear";
        }
      });
    }

    try {
      if (sessionStorage.getItem(REVIEW_UNLOCK_KEY) === "1") setUnlocked(true);
      else setUnlocked(false);
    } catch (e) {
      setUnlocked(false);
    }
  }

  function fmtTime(sec) {
    if (!isFinite(sec) || sec < 0) sec = 0;
    var m = Math.floor(sec / 60);
    var s = Math.floor(sec % 60);
    return m + ":" + (s < 10 ? "0" : "") + s;
  }

  function allListAudio() {
    return document.querySelectorAll(
      ".line-player audio, .mini-player audio, .sample audio"
    );
  }

  function pauseOthers(exceptAudio) {
    allListAudio().forEach(function (a) {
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

  function applyMasterVolume(vol, muted) {
    allListAudio().forEach(function (a) {
      a.volume = muted ? 0 : vol;
      a.muted = muted;
    });
  }

  function syncListChromeHeights() {
    var nav = document.querySelector(".topnav");
    var chrome = document.getElementById("list-chrome");
    if (nav) {
      document.documentElement.style.setProperty(
        "--nav-sticky",
        Math.ceil(nav.getBoundingClientRect().height) + "px"
      );
    }
    if (chrome) {
      document.documentElement.style.setProperty(
        "--list-chrome-h",
        Math.ceil(chrome.getBoundingClientRect().height) + "px"
      );
    }
  }

  function initListVolume() {
    var range = document.getElementById("list-volume");
    var muteBtn = document.getElementById("list-vol-mute");
    if (!range) return;

    var vol = 1;
    var muted = false;
    try {
      var stored = localStorage.getItem(VOL_KEY);
      if (stored != null) vol = Math.min(1, Math.max(0, Number(stored)));
      muted = localStorage.getItem(MUTE_KEY) === "1";
    } catch (e) {}

    range.value = String(vol);

    function syncMuteUi() {
      if (!muteBtn) return;
      muteBtn.setAttribute("aria-pressed", muted ? "true" : "false");
      muteBtn.setAttribute("aria-label", muted ? "Unmute" : "Mute");
      var on = muteBtn.querySelector(".lv-icon-on");
      var off = muteBtn.querySelector(".lv-icon-off");
      if (on) on.hidden = muted;
      if (off) off.hidden = !muted;
    }

    function commit() {
      applyMasterVolume(vol, muted);
      try {
        localStorage.setItem(VOL_KEY, String(vol));
        localStorage.setItem(MUTE_KEY, muted ? "1" : "0");
      } catch (e) {}
      syncMuteUi();
    }

    range.addEventListener("input", function () {
      vol = Number(range.value);
      if (vol > 0) muted = false;
      commit();
    });
    if (muteBtn) {
      muteBtn.addEventListener("click", function () {
        muted = !muted;
        commit();
      });
    }

    commit();
    // New audio nodes (lazy) pick up volume on play via play handler below.
    document.addEventListener(
      "play",
      function (e) {
        var a = e.target;
        if (!a || a.tagName !== "AUDIO") return;
        a.volume = muted ? 0 : vol;
        a.muted = muted;
      },
      true
    );
  }

  function initLinePlayers() {
    document.querySelectorAll(".line-player").forEach(function (wrap) {
      var audio = wrap.querySelector("audio");
      var playBtn = wrap.querySelector(".lp-play");
      var seek = wrap.querySelector(".lp-seek");
      var time = wrap.querySelector(".lp-time");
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
    initLineReviews();
    initListVolume();
    initLinePlayers();
    syncListChromeHeights();
    window.addEventListener("resize", syncListChromeHeights);
  });
})();
