/* ==========================================================================
   SRIDHA CLASSES — सामान्य टेस्ट रनर (vanilla JS, कोई dependency नहीं)
   प्रयोग: test-history-ancient-1.html
   डेटा: window.SRIDHA_HISTORY_ANCIENT_1  (assets/test-history-ancient-1.js)
   मेटा: window.SRIDHA_TEST_META           (पेज में inline)
   स्कोर: localStorage key "sridha_test_scores" (test.js के समान)
   ========================================================================== */
(function () {
  "use strict";

  var STORAGE_KEY = "sridha_test_scores";
  var STUDENT_KEY = "sridha_anonymous_student";
  if (!document.getElementById("student-gate-styles")) { var style = document.createElement("style"); style.id="student-gate-styles"; style.textContent="\n  .student-gate{margin:0 0 1.5rem;padding:1.25rem;border:1px solid #d9e4dc;border-radius:14px;background:#f7fbf8}\n  .student-gate h2{margin:0 0 .4rem}.student-gate p{margin:.35rem 0 .8rem}\n  .student-gate label{display:block;font-weight:600;margin:.6rem 0 .3rem}\n  .student-gate input{display:block;width:100%;max-width:420px;padding:.8rem;border:1px solid #aab9ae;border-radius:8px;font:inherit;margin-bottom:.8rem}\n  .student-gate-note{font-size:.88rem;color:#53645a}\n  .student-attempt-list{padding-left:1.4rem}.student-attempt-list li{margin:.35rem 0}\n  .student-latest{font-weight:700}\n"; document.head.appendChild(style); }
  var LETTERS = ["A", "B", "C", "D"];

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (typeof text === "string") node.textContent = text;
    return node;
  }

  function readScores() {
    try {
      var raw = window.localStorage.getItem(STORAGE_KEY);
      if (!raw) return [];
      var parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch (err) {
      return [];
    }
  }

  function saveScore(record) {
    try {
      var list = readScores();
      list.push(record);
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
      return true;
    } catch (err) {
      return false;
    }
  }

  function bestFor(testId) {
    var list = readScores();
    var best = null;
    for (var i = 0; i < list.length; i += 1) {
      var item = list[i];
      if (!item || item.testId !== testId) continue;
      var percent = typeof item.percent === "number" ? item.percent : 0;
      if (!best || percent > best.percent) best = item;
    }
    return best;
  }

  function formatNumber(value) {
    if (Math.abs(value - Math.round(value)) < 0.001) return String(Math.round(value));
    return value.toFixed(2).replace(/0$/, "");
  }

  function formatDate(value) {
    var d = value ? new Date(value) : new Date();
    if (isNaN(d.getTime())) return "";
    return d.getDate() + "/" + (d.getMonth() + 1) + "/" + d.getFullYear();
  }

  function pad(n) {
    return n < 10 ? "0" + n : String(n);
  }

  /* ------------------------------------------------------------------ */
  /* हब पेज: हर कार्ड पर सर्वश्रेष्ठ स्कोर (data-test-id वाले तत्व)      */
  /* ------------------------------------------------------------------ */

  function fillHubScores() {
    var nodes = document.querySelectorAll("[data-test-id][data-test-total]");
    Array.prototype.forEach.call(nodes, function (node) {
      var testId = node.getAttribute("data-test-id");
      var total = Number(node.getAttribute("data-test-total")) || 0;
      var best = bestFor(testId);
      if (best) {
        node.textContent =
          "आपका सर्वश्रेष्ठ स्कोर: " + formatNumber(best.score) + " / " + formatNumber(best.total) +
          " (" + Math.round(best.percent) + "%) · " + formatDate(best.date);
        node.classList.add("has-score");
      } else {
        node.textContent = "अभी तक कोई स्कोर दर्ज नहीं — पहला प्रयास आपका सर्वश्रेष्ठ बनेगा।";
      }
      if (total) node.setAttribute("data-test-total", String(total));
    });
  }

  var form = document.getElementById("test-form");
  if (!form) {
    fillHubScores();
    return;
  }

  var META = window.SRIDHA_TEST_META || {};
  var TEST = (META.dataKey && window[META.dataKey]) || window.SRIDHA_HISTORY_ANCIENT_1 || [];
  var TEST_ID = META.id || "history-ancient-1";
  var TITLE = META.title || "प्राचीन भारत टेस्ट 1";

  var qList = document.getElementById("q-list");
  var progressText = document.getElementById("q-progress");
  var progressFill = document.getElementById("progress-fill");
  var timerEl = document.getElementById("timer");
  var resultBox = document.getElementById("result");
  var reviewBox = document.getElementById("review");
  var reviewList = document.getElementById("review-list");
  var submitBtn = document.getElementById("submit-btn");
  var resetBtn = document.getElementById("reset-btn");
  var retryBtn = document.getElementById("retry-btn");
  var saveStatus = document.getElementById("save-status");
  var introNote = document.getElementById("intro-note");

  var TOTAL = TEST.length;
  var student = null;

  function getStudent() {
    try {
      var saved = JSON.parse(window.localStorage.getItem(STUDENT_KEY) || "null");
      if (saved && saved.id && saved.name) return saved;
    } catch (err) {}
    return null;
  }

  function ensureStudent(name) {
    var current = getStudent();
    var id = current && current.id;
    if (!id) {
      id = (window.crypto && window.crypto.randomUUID)
        ? window.crypto.randomUUID()
        : "s-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2);
    }
    student = { id: id, name: name.trim() };
    window.localStorage.setItem(STUDENT_KEY, JSON.stringify(student));
    return student;
  }

  function renderStudentGate() {
    var wrap = document.querySelector(".section .wrap");
    if (!wrap) return;
    var gate = el("section", "student-gate");
    gate.id = "student-gate";
    gate.innerHTML = '<h2>विद्यार्थी विवरण</h2><p>अपना नाम दर्ज करें। लॉगिन या पासवर्ड की आवश्यकता नहीं है।</p><label for="student-name">विद्यार्थी का नाम</label><input id="student-name" type="text" maxlength="80" autocomplete="name" placeholder="अपना नाम लिखें" required><button class="btn btn-primary" id="student-start" type="button">Start Test</button><p class="student-gate-note">आपके प्रयास इसी ब्राउज़र और डिवाइस पर सुरक्षित रहेंगे।</p><div id="student-history"></div>';
    var bar = document.getElementById("test-bar");
    wrap.insertBefore(gate, bar);
    var nameInput = gate.querySelector("#student-name");
    var old = getStudent();
    if (old) nameInput.value = old.name;
    var protectedNodes = [bar, document.getElementById("intro-note"), form, resultBox, reviewBox];
    protectedNodes.forEach(function(node){ if(node) node.hidden = true; });
    gate.querySelector("#student-start").addEventListener("click", function(){
      var name = nameInput.value.trim();
      if (!name) { nameInput.focus(); nameInput.setCustomValidity("कृपया अपना नाम लिखें।"); nameInput.reportValidity(); return; }
      nameInput.setCustomValidity("");
      ensureStudent(name);
      protectedNodes.forEach(function(node){ if(node) node.hidden = false; });
      gate.hidden = true;
      renderStudentHistory();
      startTimer();
    });
    renderStudentHistory();
  }

  function renderStudentHistory() {
    var host = document.getElementById("student-history");
    if (!host) return;
    var current = getStudent();
    if (!current) { host.textContent = ""; return; }
    var attempts = readScores().filter(function(item){ return item && item.studentId === current.id && item.testId === TEST_ID; });
    var heading = el("h3", "", "आपकी पिछली कोशिशें");
    host.textContent = "";
    host.appendChild(heading);
    host.appendChild(el("p", "", "विद्यार्थी: " + current.name + " · कुल प्रयास: " + attempts.length));
    if (!attempts.length) {
      host.appendChild(el("p", "", "इस टेस्ट का अभी कोई पुराना परिणाम नहीं है।"));
      return;
    }
    var list = el("ol", "student-attempt-list");
    attempts.slice().reverse().forEach(function(item, index){
      var row = el("li", "", "Attempt " + (attempts.length - index) + " · " + formatNumber(item.score) + "/" + item.total + " · सही " + (item.correct || 0) + " · गलत " + (item.wrong || 0) + " · " + formatDate(item.date));
      list.appendChild(row);
    });
    host.appendChild(list);
    var latest = attempts[attempts.length - 1];
    host.appendChild(el("p", "student-latest", "Last result: " + formatNumber(latest.score) + " / " + latest.total + " (" + Math.round(latest.percent) + "%)"));
  }
  var LIMIT = (META.minutes || TOTAL) * 60;
  var remaining = LIMIT;
  var timerId = null;
  var submitted = false;
  var scoreFields = {
    value: document.getElementById("score-value"),
    verdict: document.getElementById("score-verdict"),
    correct: document.getElementById("count-correct"),
    wrong: document.getElementById("count-wrong"),
    skip: document.getElementById("count-skip")
  };

  function buildPaper() {
    qList.textContent = "";
    TEST.forEach(function (item, index) {
      var block = el("article", "q-block");
      block.setAttribute("id", "q-" + (index + 1));

      var head = el("div", "q-head");
      head.appendChild(el("span", "q-num", String(index + 1)));
      head.appendChild(el("h2", "q-text", item.q));
      block.appendChild(head);

      var opts = el("div", "opts");
      item.options.forEach(function (text, oi) {
        var label = el("label", "opt");
        var input = document.createElement("input");
        input.type = "radio";
        input.name = "q" + (index + 1);
        input.value = String(oi);
        input.id = "q" + (index + 1) + "-o" + (oi + 1);

        var key = el("span", "opt-key", LETTERS[oi]);
        var span = el("span", "opt-text", text);
        label.appendChild(input);
        label.appendChild(key);
        label.appendChild(span);
        opts.appendChild(label);
      });
      block.appendChild(opts);
      qList.appendChild(block);
    });
  }

  function selectedIndex(index) {
    var checked = form.querySelector('input[name="q' + (index + 1) + '"]:checked');
    return checked ? Number(checked.value) : -1;
  }

  function answeredCount() {
    var count = 0;
    for (var i = 0; i < TOTAL; i += 1) {
      if (selectedIndex(i) !== -1) count += 1;
    }
    return count;
  }

  function updateProgress() {
    var done = answeredCount();
    progressText.textContent = done + " / " + TOTAL + " उत्तर दिए";
    progressFill.style.width = (done / TOTAL) * 100 + "%";
  }

  function renderTimer() {
    var mins = Math.floor(remaining / 60);
    var secs = remaining % 60;
    timerEl.textContent = pad(mins) + ":" + pad(secs);
    timerEl.classList.toggle("is-low", remaining <= 120);
  }

  function startTimer() {
    if (timerId) window.clearInterval(timerId);
    remaining = LIMIT;
    renderTimer();
    timerId = window.setInterval(function () {
      remaining -= 1;
      if (remaining <= 0) {
        remaining = 0;
        renderTimer();
        window.clearInterval(timerId);
        timerId = null;
        submitTest(true);
        return;
      }
      renderTimer();
    }, 1000);
  }

  function markOptions() {
    TEST.forEach(function (item, index) {
      var labels = qList.querySelectorAll("#q-" + (index + 1) + " .opt");
      var chosen = selectedIndex(index);
      Array.prototype.forEach.call(labels, function (label, oi) {
        if (oi === item.answer) label.classList.add("is-correct");
        if (oi === chosen && chosen !== item.answer) label.classList.add("is-wrong");
      });
    });
  }

  function renderReview(choices) {
    reviewList.textContent = "";
    TEST.forEach(function (item, index) {
      var chosen = choices[index];
      var state = chosen === -1 ? "skip" : chosen === item.answer ? "ok" : "bad";
      var card = el("article", "review-item is-" + state);

      var qp = el("p", "review-q");
      qp.appendChild(el("span", "q-num", String(index + 1)));
      qp.appendChild(el("span", "", item.q));
      card.appendChild(qp);

      var dl = el("dl", "review-ans");
      var mine = el("div", "review-row");
      mine.appendChild(el("dt", "", "आपका उत्तर"));
      var mineText = chosen === -1 ? "नहीं दिया" : LETTERS[chosen] + ". " + item.options[chosen];
      mine.appendChild(el("dd", "", mineText));
      dl.appendChild(mine);

      var right = el("div", "review-row");
      right.appendChild(el("dt", "", "सही उत्तर"));
      right.appendChild(el("dd", "review-correct", LETTERS[item.answer] + ". " + item.options[item.answer]));
      dl.appendChild(right);
      card.appendChild(dl);

      var explain = el("p", "q-explain");
      explain.appendChild(el("strong", "", "व्याख्या: "));
      explain.appendChild(document.createTextNode(item.explanation));
      card.appendChild(explain);

      reviewList.appendChild(card);
    });
  }

  function verdictFor(percent) {
    if (percent >= 85) return "शानदार! तैयारी मज़बूत है — पूरे प्रश्न हल करने का अभ्यास जारी रखें।";
    if (percent >= 60) return "अच्छा प्रयास। गलत प्रश्नों की व्याख्या पढ़कर अगली बार सुधार करें।";
    if (percent >= 35) return "ठीक शुरुआत। कमज़ोर टॉपिक दोहराएँ और व्याख्या ध्यान से पढ़ें।";
    return "चिंता न करें — अध्याय दोबारा पढ़कर टेस्ट दोहराएँ, स्कोर तेज़ी से सुधरेगा।";
  }

  function submitTest(auto) {
    if (submitted) return;
    submitted = true;
    if (timerId) {
      window.clearInterval(timerId);
      timerId = null;
    }

    var choices = [];
    var correct = 0;
    var wrong = 0;
    var skip = 0;

    for (var i = 0; i < TOTAL; i += 1) {
      var picked = selectedIndex(i);
      choices.push(picked);
      if (picked === -1) skip += 1;
      else if (picked === TEST[i].answer) correct += 1;
      else wrong += 1;
    }

    var score = correct - wrong * 0.25;
    var percent = (score / TOTAL) * 100;

    form.querySelectorAll("input").forEach(function (input) {
      input.disabled = true;
    });
    submitBtn.hidden = true;
    markOptions();
    renderReview(choices);

    scoreFields.value.textContent = formatNumber(score) + " / " + TOTAL;
    scoreFields.verdict.textContent = verdictFor(percent);
    scoreFields.correct.textContent = String(correct);
    scoreFields.wrong.textContent = String(wrong);
    scoreFields.skip.textContent = String(skip);

    resultBox.hidden = false;
    reviewBox.hidden = false;

    var currentStudent = getStudent();
    var saved = saveScore({
      studentId: currentStudent ? currentStudent.id : "",
      studentName: currentStudent ? currentStudent.name : "",
      testId: TEST_ID,
      title: TITLE,
      score: score,
      total: TOTAL,
      percent: Math.round(percent * 10) / 10,
      correct: correct,
      wrong: wrong,
      skip: skip,
      answers: choices,
      date: new Date().toISOString()
    });

    if (auto) {
      introNote.textContent = "समय समाप्त हो गया — टेस्ट स्वयं जमा हो गया है। नीचे अपना स्कोर और समीक्षा देखें।";
      introNote.classList.add("note-green");
    }
    saveStatus.textContent = saved
      ? "परिणाम और प्रयास संख्या इस डिवाइस के ब्राउज़र में सहेज दी गई है।"
      : "इस ब्राउज़र में परिणाम सहेजा नहीं जा सका — स्कोर केवल इसी स्क्रीन पर दिख रहा है।";
    renderStudentHistory();

    if (typeof resultBox.scrollIntoView === "function") {
      resultBox.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function resetTest() {
    if (timerId) {
      window.clearInterval(timerId);
      timerId = null;
    }
    submitted = false;
    form.reset();
    form.querySelectorAll("input").forEach(function (input) {
      input.disabled = false;
    });
    form.querySelectorAll(".opt").forEach(function (label) {
      label.classList.remove("is-correct", "is-wrong", "is-picked");
    });
    resultBox.hidden = true;
    reviewBox.hidden = true;
    reviewList.textContent = "";
    submitBtn.hidden = false;
    saveStatus.textContent = "";
    introNote.textContent = META.instructions || "";
    introNote.classList.remove("note-green");
    updateProgress();
    startTimer();
    if (typeof qList.scrollIntoView === "function") {
      qList.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  if (!TOTAL) {
    qList.textContent = "प्रश्न लोड नहीं हो सके। कृपया पेज दोबारा खोलें।";
    return;
  }

  buildPaper();
  updateProgress();
  renderStudentGate();

  form.addEventListener("change", function (event) {
    if (!event.target || event.target.type !== "radio") return;
    var block = event.target.closest(".q-block");
    if (block) {
      block.querySelectorAll(".opt").forEach(function (label) {
        label.classList.remove("is-picked");
      });
      var label = event.target.closest(".opt");
      if (label) label.classList.add("is-picked");
    }
    updateProgress();
  });

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    submitTest(false);
  });

  resetBtn.addEventListener("click", resetTest);
  if (retryBtn) retryBtn.addEventListener("click", resetTest);
})();
