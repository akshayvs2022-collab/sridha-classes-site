/* ==========================================================================
   SRIDHA CLASSES — shared behaviour (vanilla JS, no dependencies)
   ========================================================================== */
(function () {
  "use strict";

  /* Student login removed: all public site pages remain accessible. */

  /* ---------- Mobile navigation ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");

  /* ---------- Course navigation link (shared across all site pages) ---------- */
  if (nav) {
    var navList = nav.querySelector("ul");
    if (navList && !navList.querySelector('[data-course-nav-link]')) {
      var courseItem = document.createElement("li");
      var courseLink = document.createElement("a");
      courseLink.className = "nav-link";
      courseLink.href = "index.html#courses";
      courseLink.textContent = "कोर्स";
      courseLink.setAttribute("data-course-nav-link", "");
      if (window.location.hash === "#courses" &&
          (window.location.pathname.endsWith("/index.html") || window.location.pathname.endsWith("/"))) {
        courseLink.setAttribute("aria-current", "page");
      }
      courseItem.appendChild(courseLink);
      var homeItem = navList.querySelector('a[href="index.html"]');
      if (homeItem && homeItem.parentNode) {
        homeItem.parentNode.insertAdjacentElement("afterend", courseItem);
      } else {
        navList.insertBefore(courseItem, navList.firstChild);
      }
    }
  }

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

  /* Student Login navigation link removed. */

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
