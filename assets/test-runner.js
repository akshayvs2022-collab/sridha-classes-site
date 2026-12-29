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
  if (!document.getElementById("student-gate-styles")) { var style = document.createElement("style"); style.id="student-gate-styles"; style.textContent="\n  .student-gate{margin:0 0 1.5rem;padding:1.25rem;border:1px solid #d9e4dc;border-radius:14px;background:#f7fbf8}\n  .student-gate h2{margin:0 0 .4rem}.student-gate p{margin:.35rem 0 .8rem}\n  .student-gate label{display:block;font-weight:600;margin:.6rem 0 .3rem}\n  .student-gate input{display:block;width:100%;max-width:420px;padding:.8rem;border:1px solid #aab9ae;border-radius:8px;font:inherit;margin-bottom:.8rem}\n  .student-gate-note{font-size:.88rem;color:#53645a}\n  .student-attempt-list{padding-left:1.4rem}.student-attempt-list li{margin:.35rem 0}\n  .student-latest{font-weight:700}\n  .student-auth-actions{display:flex;gap:.6rem;flex-wrap:wrap;margin:.8rem 0}\n  #student-auth-status{font-size:.92rem;font-weight:600}\n"; document.head.appendChild(style); }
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

  // Render numbered statements (1., 2., 3.) on separate lines in every test.
  function formatQuestionText(value) {
    return String(value == null ? "" : value).replace(/\s+((?:\d+|I{1,3}|IV|V|VI{0,3}|IX|X)[.)]\s+)/g, "\n$1");
  }

  // [[frac:numerator|denominator]] renders as a stacked fraction.
  function appendQuestionContent(node, value) {
    var source = String(value == null ? "" : value);
    var pattern = /\[\[frac:([^|\]]+)\|([^\]]+)\]\]/g;
    var last = 0, match;
    while ((match = pattern.exec(source))) {
      if (match.index > last) node.appendChild(document.createTextNode(source.slice(last, match.index)));
      var fraction = el("span", "math-fraction");
      fraction.appendChild(el("span", "fraction-numerator", match[1]));
      fraction.appendChild(el("span", "fraction-denominator", match[2]));
      node.appendChild(fraction);
      last = pattern.lastIndex;
    }
    if (last < source.length) node.appendChild(document.createTextNode(source.slice(last)));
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
  var student = { id: "anonymous", name: "अतिथि विद्यार्थी" };

  var LIMIT = (META.minutes || TOTAL) * 60;
  var PENALTY = typeof META.penalty === "number" ? META.penalty : 0.25;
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
      var questionText = el("h2", "q-text");\n      appendQuestionContent(questionText, formatQuestionText(item.q));\n      head.appendChild(questionText);
      block.appendChild(head);

      if (item.match && item.match.left && item.match.right) {
        var matching = el("div", "matching-pairs");
        [["सूची-I", item.match.left], ["सूची-II", item.match.right]].forEach(function (group) {
          var column = el("div", "matching-column");
          column.appendChild(el("h3", "matching-heading", group[0]));
          group[1].forEach(function (pair) {
            var row = el("div", "matching-row");
            row.appendChild(el("span", "matching-code", pair[0]));
            row.appendChild(el("span", "matching-label", pair[1]));
            column.appendChild(row);
          });
          matching.appendChild(column);
        });
        block.appendChild(matching);
      }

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
      var reviewQuestionText = el("span", "review-question-content");
      appendQuestionContent(reviewQuestionText, formatQuestionText(item.q));
      reviewQuestionText.style.whiteSpace = "pre-line";
      qp.appendChild(reviewQuestionText);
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

      var explain = el("div", "q-explain-wrap");
      var explainHead = el("div", "q-explain-head");
      var explainText = el("p", "q-explain");
      explainText.appendChild(el("strong", "", "व्याख्या: "));
      explainText.appendChild(document.createTextNode(item.explanation));
      var commentButton = el("button", "q-comment-toggle", "टिप्पणी करें");
      commentButton.type = "button";
      commentButton.setAttribute("aria-expanded", "false");
      explainHead.appendChild(explainText);
      explainHead.appendChild(commentButton);
      explain.appendChild(explainHead);

      var commentPanel = el("div", "q-comment-panel");
      commentPanel.hidden = true;
      var commentInput = document.createElement("textarea");
      commentInput.className = "q-comment-input";
      commentInput.rows = 2;
      commentInput.maxLength = 1000;
      commentInput.placeholder = "इस प्रश्न या व्याख्या पर अपना सवाल/सुझाव लिखें…";
      var commentActions = el("div", "q-comment-actions");
      var saveComment = el("button", "q-comment-save", "टिप्पणी सेव करें");
      saveComment.type = "button";
      var commentStatus = el("span", "q-comment-status", "");
      commentActions.appendChild(saveComment);
      commentActions.appendChild(commentStatus);
      commentPanel.appendChild(commentInput);
      commentPanel.appendChild(commentActions);
      explain.appendChild(commentPanel);

      var commentKey = "sridha_question_comments_" + TEST_ID;
      function readQuestionComment() {
        try {
          var comments = JSON.parse(window.localStorage.getItem(commentKey) || "{}");
          return comments[String(index + 1)] || "";
        } catch (err) { return ""; }
      }
      commentInput.value = readQuestionComment();
      if (commentInput.value) commentStatus.textContent = "पहले की टिप्पणी सेव है।";
      commentButton.addEventListener("click", function () {
        commentPanel.hidden = !commentPanel.hidden;
        commentButton.setAttribute("aria-expanded", String(!commentPanel.hidden));
        commentButton.textContent = commentPanel.hidden ? "टिप्पणी करें" : "टिप्पणी बंद करें";
        if (!commentPanel.hidden) commentInput.focus();
      });
      saveComment.addEventListener("click", function () {
        try {
          var comments = JSON.parse(window.localStorage.getItem(commentKey) || "{}");
          var value = commentInput.value.trim();
          if (value) comments[String(index + 1)] = value;
          else delete comments[String(index + 1)];
          window.localStorage.setItem(commentKey, JSON.stringify(comments));
          commentStatus.textContent = value ? "टिप्पणी सेव हो गई।" : "टिप्पणी हटा दी गई।";
        } catch (err) {
          commentStatus.textContent = "सेव नहीं हुआ — browser storage उपलब्ध नहीं है।";
        }
      });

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

    var MARKS_PER_QUESTION = typeof META.marksPerQuestion === "number" ? META.marksPerQuestion : 1;
    var maxScore = TOTAL * MARKS_PER_QUESTION;
    var score = (correct - wrong * PENALTY) * MARKS_PER_QUESTION;
    var percent = maxScore ? (score / maxScore) * 100 : 0;

    form.querySelectorAll("input").forEach(function (input) {
      input.disabled = true;
    });
    submitBtn.hidden = true;
    markOptions();
    renderReview(choices);

    scoreFields.value.textContent = formatNumber(score) + " / " + formatNumber(maxScore);
    scoreFields.verdict.textContent = verdictFor(percent);
    scoreFields.correct.textContent = String(correct);
    scoreFields.wrong.textContent = String(wrong);
    scoreFields.skip.textContent = String(skip);

    resultBox.hidden = false;
    reviewBox.hidden = false;

    var currentStudent = student;
    var localSaved = saveScore({
      studentId: currentStudent ? currentStudent.id : "",
      studentName: currentStudent ? currentStudent.name : "",
      testId: TEST_ID, title: TITLE, score: score, total: TOTAL,
      percent: Math.round(percent * 10) / 10, correct: correct, wrong: wrong,
      skip: skip, answers: choices, date: new Date().toISOString()
    });
    saveStatus.textContent = localSaved
      ? "परिणाम इसी ब्राउज़र में सुरक्षित कर दिया गया है।"
      : "परिणाम सहेजा नहीं जा सका — कृपया दोबारा प्रयास करें।";

    if (auto) {
      introNote.textContent = "समय समाप्त हो गया — टेस्ट स्वयं जमा हो गया है। नीचे अपना स्कोर और समीक्षा देखें।";
      introNote.classList.add("note-green");
    }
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
  startTimer();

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
