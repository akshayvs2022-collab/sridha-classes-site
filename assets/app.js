/* ==========================================================================
   SRIDHA CLASSES — shared behaviour (vanilla JS, no dependencies)
   ========================================================================== */
(function () {
  "use strict";

  /* ---------- Central SRIDHA student account preview gate ---------- */
  var sitePath = window.location.pathname;
  var lowerPath = sitePath.toLowerCase();
  var isLoginPage = lowerPath.slice(-10) === "/login.html";
  var isHomePage = sitePath === "/" || lowerPath.slice(-11) === "/index.html";
  var isCurrentAffairsPage = lowerPath.indexOf("current-affairs") !== -1;
  var isNotesPage = lowerPath.slice(-10) === "/notes.html";
  var isContactPage = lowerPath.slice(-13) === "/contact.html";
  var isPublicPage = isLoginPage || isHomePage || isCurrentAffairsPage || isNotesPage || isContactPage;
  var isAuthCallback = window.location.hash.indexOf("access_token=") !== -1;

  // Public pages remain fully open. Other pages show a preview and require login for the rest.
  if (!isPublicPage && !isAuthCallback) {
    var authScript = document.createElement("script");
    authScript.src = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2";
    authScript.onload = function () {
      if (!window.supabase || !window.supabase.createClient) return;
      var accountClient = window.supabase.createClient(
        "https://hqeihrfdcaxwctdnlpev.supabase.co",
        "sb_publishable_hnvzmexAYZWvkVXAsPWgfg_5oSBYcFR"
      );
      accountClient.auth.getSession().then(function (result) {
        if (!result.error && result.data.session) return;
        var main = document.querySelector("main");
        if (!main || main.querySelector("[data-login-preview-gate]")) return;

        var preview = main.firstElementChild;
        var locked = document.createElement("div");
        locked.className = "sridha-locked-content";
        while (preview && preview.nextElementSibling) {
          locked.appendChild(preview.nextElementSibling);
        }
        if (locked.children.length) {
          main.appendChild(locked);
        } else {
          locked.textContent = "इस सामग्री को देखने के लिए Student Login आवश्यक है।";
          main.appendChild(locked);
        }

        var style = document.createElement("style");
        style.textContent =
          ".sridha-locked-content{position:relative;max-height:260px;overflow:hidden;filter:blur(3px);opacity:.62;pointer-events:none;user-select:none}" +
          ".sridha-locked-content:after{content:'';position:absolute;inset:0;background:linear-gradient(transparent,#fff)}" +
          ".sridha-login-gate{max-width:760px;margin:1.5rem auto 3rem;padding:1.5rem 1.25rem;text-align:center;background:#fff;border:1px solid #d9e2da;border-radius:16px;box-shadow:0 8px 26px rgba(15,81,50,.10);position:relative;z-index:2}" +
          ".sridha-login-gate h2{color:#0b3d26;margin:.2rem 0 .6rem}.sridha-login-gate p{margin:.4rem 0 1rem}.sridha-login-gate a{display:inline-block;padding:.75rem 1.25rem;border-radius:8px;background:#0f5132;color:#fff;text-decoration:none;font-weight:700}";
        document.head.appendChild(style);

        var gateCard = document.createElement("section");
        gateCard.className = "sridha-login-gate";
        gateCard.setAttribute("data-login-preview-gate", "");
        gateCard.innerHTML = "<h2>पूरी सामग्री देखने के लिए Login करें</h2><p>आप इस पेज का preview देख सकते हैं। पूरी अध्ययन सामग्री, प्रश्न और सुविधाएँ खोलने के लिए अपना free Student Account इस्तेमाल करें।</p>";
        var loginLink = document.createElement("a");
        loginLink.textContent = "Student Login / Create Free Account";
        var returnTo = window.location.pathname + window.location.search + window.location.hash;
        loginLink.href = new URL("../login.html?returnTo=" + encodeURIComponent(returnTo), document.querySelector('script[src*="assets/app.js"]').src).href;
        gateCard.appendChild(loginLink);
        main.appendChild(gateCard);
      });
    };
    document.head.appendChild(authScript);
  }

  /* ---------- Mobile navigation ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");

  function closeNav() {
    if (!nav || !toggle) return;
    nav.classList.remove("is-open");
    toggle.setAttribute("aria-expanded", "false");
    toggle.setAttribute("aria-label", "मेन्यू खोलें");
  }

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      if (open) {
        closeNav();
      } else {
        nav.classList.add("is-open");
        toggle.setAttribute("aria-expanded", "true");
        toggle.setAttribute("aria-label", "मेन्यू बंद करें");
      }
    });

    nav.addEventListener("click", function (event) {
      if (event.target.closest("a") && window.matchMedia("(max-width: 1023px)").matches) {
        closeNav();
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeNav();
    });

    window.addEventListener("resize", function () {
      if (window.matchMedia("(min-width: 1024px)").matches) closeNav();
    });
  }

  /* ---------- Site-wide student account link ---------- */
  if (nav) {
    var navList = nav.querySelector("ul");
    var hasStudentLoginLink = navList && navList.querySelector('a[href$="login.html"], a[href*="/login.html"]');
    if (navList && !hasStudentLoginLink && !nav.querySelector('[data-student-account-link]')) {
      var accountItem = document.createElement("li");
      accountItem.setAttribute("data-student-account-link", "");
      var accountLink = document.createElement("a");
      accountLink.className = "nav-link nav-account-link";
      var sharedScript = document.querySelector('script[src*="assets/app.js"]');
      accountLink.href = sharedScript ? new URL("../login.html", sharedScript.src).href : "login.html";
      accountLink.textContent = "Student Login";
      accountItem.appendChild(accountLink);
      navList.appendChild(accountItem);
    }
  }

  /* ---------- Sticky header shadow ---------- */
  var header = document.querySelector(".site-header");
  if (header) {
    var onScroll = function () {
      header.classList.toggle("is-stuck", window.scrollY > 8);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* ---------- Home: course group selector ---------- */
  var courseChips = Array.prototype.slice.call(document.querySelectorAll("[data-course-filter]"));
  var courseCards = Array.prototype.slice.call(document.querySelectorAll("[data-course-exam]"));

  function applyCourseFilter(value) {
    courseCards.forEach(function (card) {
      var exams = (card.getAttribute("data-course-exam") || "").split(" ");
      var show = value === "all" || exams.indexOf(value) !== -1;
      card.hidden = !show;
    });
  }

  if (courseChips.length && courseCards.length) {
    courseChips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var value = chip.getAttribute("data-course-filter");
        courseChips.forEach(function (other) {
          other.setAttribute("aria-pressed", String(other === chip));
        });
        applyCourseFilter(value);
      });
    });
  }

  /* ---------- Current affairs: search + exam filter ---------- */
  var caSearch = document.getElementById("ca-search");
  var caChips = Array.prototype.slice.call(document.querySelectorAll("[data-exam-filter]"));
  var caItems = Array.prototype.slice.call(document.querySelectorAll("[data-ca-item]"));
  var caEmpty = document.getElementById("ca-empty");
  var caCount = document.getElementById("ca-count");
  var activeExam = "all";

  function normalise(text) {
    return (text || "").toLowerCase().replace(/\s+/g, " ").trim();
  }

  function applyCaFilter() {
    if (!caItems.length) return;
    var query = normalise(caSearch ? caSearch.value : "");
    var visible = 0;

    caItems.forEach(function (item) {
      var exams = (item.getAttribute("data-exam") || "").split(" ");
      var haystack = normalise(item.getAttribute("data-search") || item.textContent);
      var examOk = activeExam === "all" || exams.indexOf(activeExam) !== -1;
      var textOk = !query || haystack.indexOf(query) !== -1;
      var show = examOk && textOk;
      item.hidden = !show;
      if (show) visible += 1;
    });

    if (caEmpty) caEmpty.hidden = visible !== 0;
    if (caCount) {
      caCount.textContent =
        visible === 0 ? "कोई परिणाम नहीं मिला" : visible + " डाइजेस्ट दिखाए जा रहे हैं";
    }
  }

  if (caSearch || caChips.length) {
    if (caSearch) {
      caSearch.addEventListener("input", applyCaFilter);
      caSearch.addEventListener("search", applyCaFilter);
    }
    caChips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        activeExam = chip.getAttribute("data-exam-filter");
        caChips.forEach(function (other) {
          other.setAttribute("aria-pressed", String(other === chip));
        });
        applyCaFilter();
      });
    });
    applyCaFilter();
  }

  /* ---------- Enquiry form → WhatsApp (no backend) ---------- */
  var form = document.getElementById("enquiry-form");
  if (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var data = new FormData(form);
      var name = String(data.get("name") || "").trim();
      var exam = String(data.get("exam") || "").trim();
      var message = String(data.get("message") || "").trim();

      if (!name) {
        var nameField = form.querySelector("#enq-name");
        if (nameField) nameField.focus();
        return;
      }

      var lines = [
        "नमस्ते SRIDHA CLASSES, मेरा नाम " + name + " है।",
        "मैं " + exam + " की तैयारी के लिए जानकारी लेना चाहता/चाहती हूँ।"
      ];
      if (message) lines.push("मेरा प्रश्न: " + message);
      lines.push("कृपया बैच, समय और अध्ययन सामग्री की जानकारी भेजें।");

      var url = "https://wa.me/917454840610?text=" + encodeURIComponent(lines.join("\n"));
      window.location.href = url;
    });
  }

  /* ---------- Footer year ---------- */
  var yearEls = document.querySelectorAll("[data-year]");
  var year = String(new Date().getFullYear());
  Array.prototype.forEach.call(yearEls, function (el) {
    el.textContent = year;
  });
})();
