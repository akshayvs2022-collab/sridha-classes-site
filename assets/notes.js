/* ==========================================================================
   SRIDHA CLASSES — student notes (vanilla JS, no dependencies)
   Digest page: tick topics -> build a note -> copy / download / save.
   Storage layer: localStorage key "sridha_student_notes".
   Exposes window.SridhaNotes for my-notes.html.
   ========================================================================== */
(function () {
  "use strict";

  var KEY = "sridha_student_notes";
  var storageOk = null;

  /* ---------- storage layer ---------- */

  function storageAvailable() {
    if (storageOk !== null) return storageOk;
    try {
      var probe = "__sridha_probe__";
      window.localStorage.setItem(probe, "1");
      window.localStorage.removeItem(probe);
      storageOk = true;
    } catch (err) {
      storageOk = false;
    }
    return storageOk;
  }

  function cleanNote(n) {
    if (!n || typeof n !== "object") return null;
    if (typeof n.id !== "string" || !n.id) return null;
    return {
      id: n.id,
      title: typeof n.title === "string" && n.title ? n.title : "मेरा नोट",
      digestTitle: typeof n.digestTitle === "string" ? n.digestTitle : "",
      date: typeof n.date === "string" ? n.date : "",
      text: typeof n.text === "string" ? n.text : "",
      createdAt: typeof n.createdAt === "number" ? n.createdAt : Date.parse(n.createdAt) || 0
    };
  }

  function loadNotes() {
    if (!storageAvailable()) return [];
    try {
      var raw = window.localStorage.getItem(KEY);
      if (!raw) return [];
      var data = JSON.parse(raw);
      if (!Array.isArray(data)) return [];
      var out = [];
      for (var i = 0; i < data.length; i += 1) {
        var note = cleanNote(data[i]);
        if (note) out.push(note);
      }
      return out;
    } catch (err) {
      return [];
    }
  }

  function writeNotes(list) {
    if (!storageAvailable()) return false;
    try {
      window.localStorage.setItem(KEY, JSON.stringify(list));
      return true;
    } catch (err) {
      return false;
    }
  }

  function addNote(note) {
    var list = loadNotes();
    list.unshift(note);
    return writeNotes(list);
  }

  function removeNote(id) {
    var list = loadNotes().filter(function (n) { return n.id !== id; });
    return writeNotes(list);
  }

  function updateNote(id, changes) {
    var list = loadNotes().map(function (n) {
      if (n.id !== id) return n;
      var merged = {};
      for (var k in n) { if (Object.prototype.hasOwnProperty.call(n, k)) merged[k] = n[k]; }
      for (var c in changes) { if (Object.prototype.hasOwnProperty.call(changes, c)) merged[c] = changes[c]; }
      merged.id = id;
      return merged;
    });
    return writeNotes(list);
  }

  function makeId() {
    return "n_" + Date.now().toString(36) + "_" + Math.random().toString(36).slice(2, 8);
  }

  /* ---------- text helpers ---------- */

  function tidy(text) {
    return String(text || "").replace(/\s+/g, " ").trim();
  }

  function safeFileName(title) {
    var name = tidy(title).replace(/[\\/:*?"<>|\u0000-\u001f]/g, "-").slice(0, 70);
    if (!name) name = "sridha-note";
    return name + ".txt";
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () {
        return legacyCopy(text);
      });
    }
    return legacyCopy(text);
  }

  function legacyCopy(text) {
    return new Promise(function (resolve, reject) {
      try {
        var ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.top = "-1000px";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        ta.setSelectionRange(0, ta.value.length);
        var ok = document.execCommand && document.execCommand("copy");
        document.body.removeChild(ta);
        if (ok) resolve();
        else reject(new Error("copy-failed"));
      } catch (err) {
        reject(err);
      }
    });
  }

  function downloadText(text, filename) {
    try {
      var blob = new Blob(["\ufeff", text], { type: "text/plain;charset=utf-8" });
      var url = URL.createObjectURL(blob);
      var a = document.createElement("a");
      a.href = url;
      a.download = filename || "sridha-note.txt";
      a.rel = "noopener";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
      return true;
    } catch (err) {
      return false;
    }
  }

  /* ---------- public API ---------- */

  window.SridhaNotes = {
    KEY: KEY,
    available: storageAvailable,
    load: loadNotes,
    add: addNote,
    remove: removeNote,
    update: updateNote,
    makeId: makeId,
    copyText: copyText,
    downloadText: downloadText,
    fileName: safeFileName
  };

  /* ======================================================================
     Digest page UI — only runs when an article with h3 sections exists
     ====================================================================== */

  function initDigest() {
    var article = document.querySelector("article.prose");
    if (!article) return;

    var headings = article.querySelectorAll("h3");
    if (!headings.length) return;

    var pageTitleEl = document.querySelector("main h1");
    var digestTitle = tidy(pageTitleEl ? pageTitleEl.textContent : document.title);
    var dateEl = document.querySelector(".date-badge");
    var digestDate = tidy(dateEl ? dateEl.textContent : "");

    var items = [];

    Array.prototype.forEach.call(headings, function (h3) {
      var heading = tidy(h3.textContent);
      var parts = [];
      var node = h3.nextElementSibling;

      while (node) {
        var tag = node.tagName;
        if (node.classList && node.classList.contains("note-pick")) {
          node = node.nextElementSibling;
          continue;
        }
        if (tag === "P") {
          var pText = tidy(node.textContent);
          if (pText) parts.push(pText);
        } else if (tag === "UL" || tag === "OL") {
          Array.prototype.forEach.call(node.children, function (li) {
            if (li.tagName !== "LI") return;
            var liText = tidy(li.textContent);
            if (liText) parts.push("- " + liText);
          });
        } else {
          break;
        }
        node = node.nextElementSibling;
      }

      items.push({ heading: heading, body: parts.join("\n") });
    });

    if (!items.length) return;

    /* ----- checkbox next to each heading ----- */

    Array.prototype.forEach.call(headings, function (h3, index) {
      var item = items[index];
      if (!item) return;

      var id = "note-pick-" + index;
      var label = document.createElement("label");
      label.className = "note-pick";
      label.setAttribute("for", id);

      var box = document.createElement("input");
      box.type = "checkbox";
      box.id = id;
      box.value = String(index);
      box.setAttribute("data-note-index", String(index));

      var text = document.createElement("span");
      text.className = "note-pick-text";
      text.textContent = "+ नोट में जोड़ें";

      label.appendChild(box);
      label.appendChild(text);
      h3.insertAdjacentElement("afterend", label);
    });

    /* ----- sticky bottom bar ----- */

    var bar = document.createElement("div");
    bar.className = "note-bar";
    bar.hidden = true;

    var barInner = document.createElement("div");
    barInner.className = "note-bar-inner";

    var countEl = document.createElement("p");
    countEl.className = "note-bar-count";
    countEl.setAttribute("aria-live", "polite");

    var barBtn = document.createElement("button");
    barBtn.type = "button";
    barBtn.className = "btn btn-saffron note-bar-btn";
    barBtn.textContent = "नोट्स बनाएँ";

    barInner.appendChild(countEl);
    barInner.appendChild(barBtn);
    bar.appendChild(barInner);
    document.body.appendChild(bar);

    function selectedIndexes() {
      var picked = [];
      Array.prototype.forEach.call(article.querySelectorAll("[data-note-index]"), function (box) {
        if (box.checked) picked.push(Number(box.getAttribute("data-note-index")));
      });
      picked.sort(function (a, b) { return a - b; });
      return picked;
    }

    function refreshBar() {
      var picked = selectedIndexes();
      bar.hidden = picked.length === 0;
      document.body.classList.toggle("note-bar-open", picked.length > 0);
      if (!picked.length) return;
      countEl.textContent = picked.length + " टॉपिक चुने गए";
      barBtn.textContent = "नोट्स बनाएँ (" + picked.length + ")";
    }

    article.addEventListener("change", function (event) {
      var box = event.target;
      if (!box || !box.hasAttribute || !box.hasAttribute("data-note-index")) return;
      var label = box.closest ? box.closest(".note-pick") : null;
      if (label) label.classList.toggle("is-checked", box.checked);
      refreshBar();
    });

    /* ----- build note text ----- */

    function buildNoteText(picked) {
      var head = digestTitle;
      if (digestDate) head += "\n" + digestDate;
      var blocks = picked.map(function (i) {
        var item = items[i];
        return item.body ? item.heading + "\n" + item.body : item.heading;
      });
      return head + "\n\n" + blocks.join("\n\n") + "\n";
    }

    /* ----- panel ----- */

    var panel = null;
    var lastFocus = null;
    var currentText = "";
    var savedThisRound = false;

    function closePanel() {
      if (!panel) return;
      panel.hidden = true;
      panel.setAttribute("aria-hidden", "true");
      document.body.classList.remove("note-open");
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    }

    function setStatus(msg, tone) {
      if (!panel) return;
      var el = panel.querySelector("[data-note-status]");
      if (!el) return;
      el.textContent = msg || "";
      el.className = "note-status" + (tone ? " is-" + tone : "");
    }

    function buildPanel() {
      panel = document.createElement("div");
      panel.className = "note-panel";
      panel.hidden = true;
      panel.setAttribute("role", "dialog");
      panel.setAttribute("aria-modal", "true");
      panel.setAttribute("aria-labelledby", "note-panel-title");
      panel.setAttribute("aria-hidden", "true");

      var dialog = document.createElement("div");
      dialog.className = "note-dialog";

      var head = document.createElement("div");
      head.className = "note-dialog-head";

      var h2 = document.createElement("h2");
      h2.id = "note-panel-title";
      h2.textContent = "अपने नोट्स बनाएँ";

      var closeBtn = document.createElement("button");
      closeBtn.type = "button";
      closeBtn.className = "note-close";
      closeBtn.setAttribute("aria-label", "बंद करें");
      closeBtn.textContent = "✕";

      head.appendChild(h2);
      head.appendChild(closeBtn);

      var body = document.createElement("div");
      body.className = "note-dialog-body";

      var titleLabel = document.createElement("label");
      titleLabel.className = "note-field-label";
      titleLabel.setAttribute("for", "note-title");
      titleLabel.textContent = "नोट का शीर्षक";

      var titleInput = document.createElement("input");
      titleInput.type = "text";
      titleInput.id = "note-title";
      titleInput.className = "note-title-input";
      titleInput.setAttribute("autocomplete", "off");

      var previewLabel = document.createElement("p");
      previewLabel.className = "note-field-label";
      previewLabel.textContent = "नोट का पूर्वावलोकन";

      var preview = document.createElement("pre");
      preview.className = "note-preview";
      preview.setAttribute("tabindex", "0");

      var actions = document.createElement("div");
      actions.className = "note-actions";

      var copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "btn btn-outline btn-sm";
      copyBtn.setAttribute("data-note-action", "copy");
      copyBtn.textContent = "कॉपी करें";

      var dlBtn = document.createElement("button");
      dlBtn.type = "button";
      dlBtn.className = "btn btn-outline btn-sm";
      dlBtn.setAttribute("data-note-action", "download");
      dlBtn.textContent = ".txt डाउनलोड";

      var saveBtn = document.createElement("button");
      saveBtn.type = "button";
      saveBtn.className = "btn btn-primary btn-sm";
      saveBtn.setAttribute("data-note-action", "save");
      saveBtn.textContent = "सेव करें";

      actions.appendChild(copyBtn);
      actions.appendChild(dlBtn);
      actions.appendChild(saveBtn);

      var status = document.createElement("p");
      status.className = "note-status";
      status.setAttribute("data-note-status", "");
      status.setAttribute("aria-live", "polite");

      body.appendChild(titleLabel);
      body.appendChild(titleInput);
      body.appendChild(previewLabel);
      body.appendChild(preview);
      body.appendChild(actions);
      body.appendChild(status);

      var hint = document.createElement("p");
      hint.className = "note-storage-hint";
      if (storageAvailable()) {
        hint.textContent = "सेव किए नोट्स इसी ब्राउज़र में रहते हैं — मेरे नोट्स पेज पर देखें।";
      } else {
        hint.textContent = "इस ब्राउज़र में सेव उपलब्ध नहीं है (प्राइवेट मोड?) — कृपया .txt डाउनलोड करें।";
        saveBtn.disabled = true;
      }

      var myNotes = document.createElement("a");
      myNotes.className = "note-mynotes-link";
      myNotes.href = "my-notes.html";
      myNotes.textContent = "मेरे नोट्स देखें →";

      body.appendChild(hint);
      body.appendChild(myNotes);

      dialog.appendChild(head);
      dialog.appendChild(body);
      panel.appendChild(dialog);
      document.body.appendChild(panel);

      /* events */
      closeBtn.addEventListener("click", closePanel);

      panel.addEventListener("click", function (event) {
        if (event.target === panel) closePanel();
      });

      document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && panel && !panel.hidden) closePanel();
      });

      copyBtn.addEventListener("click", function () {
        copyText(currentText).then(function () {
          setStatus("नोट कॉपी हो गया ✓", "ok");
        }).catch(function () {
          setStatus("कॉपी नहीं हो सका — टेक्स्ट चुनकर मैन्युअली कॉपी करें।", "warn");
        });
      });

      dlBtn.addEventListener("click", function () {
        var ok = downloadText(currentText, safeFileName(titleInput.value));
        setStatus(ok ? ".txt फ़ाइल डाउनलोड हो रही है ✓" : "डाउनलोड नहीं हो सका।", ok ? "ok" : "warn");
      });

      saveBtn.addEventListener("click", function () {
        if (savedThisRound) {
          setStatus("यह नोट पहले ही सेव हो चुका है ✓", "ok");
          return;
        }
        if (!storageAvailable()) {
          setStatus("सेव उपलब्ध नहीं — .txt डाउनलोड करें।", "warn");
          return;
        }
        var title = tidy(titleInput.value) || (digestTitle + (digestDate ? " — " + digestDate : ""));
        var note = {
          id: makeId(),
          title: title,
          digestTitle: digestTitle,
          date: digestDate,
          text: currentText,
          createdAt: Date.now()
        };
        if (addNote(note)) {
          savedThisRound = true;
          saveBtn.textContent = "सेव हो गया ✓";
          saveBtn.disabled = true;
          setStatus("नोट सेव हो गया — 'मेरे नोट्स' पेज पर देखें।", "ok");
        } else {
          setStatus("सेव नहीं हो सका (स्टोरेज भरा हो सकता है) — .txt डाउनलोड करें।", "warn");
        }
      });

      titleInput.addEventListener("input", function () {
        if (savedThisRound) return;
      });
    }

    function openPanel() {
      var picked = selectedIndexes();
      if (!picked.length) return;
      if (!panel) buildPanel();

      currentText = buildNoteText(picked);
      savedThisRound = false;

      var titleInput = panel.querySelector("#note-title");
      titleInput.value = digestTitle + (digestDate ? " — " + digestDate : "");
      titleInput.disabled = false;

      var preview = panel.querySelector(".note-preview");
      preview.textContent = currentText;

      var saveBtn = panel.querySelector('[data-note-action="save"]');
      if (saveBtn) {
        saveBtn.textContent = "सेव करें";
        saveBtn.disabled = !storageAvailable();
      }
      setStatus("", "");

      lastFocus = document.activeElement;
      panel.hidden = false;
      panel.setAttribute("aria-hidden", "false");
      document.body.classList.add("note-open");
      titleInput.focus();
      titleInput.select();
    }

    barBtn.addEventListener("click", openPanel);
    refreshBar();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initDigest);
  } else {
    initDigest();
  }
})();
