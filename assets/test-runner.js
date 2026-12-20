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

  var supabaseClient = window.supabase && window.supabase.createClient
    ? window.supabase.createClient("https://hqeihrfdcaxwctdnlpev.supabase.co", "sb_publishable_hnvzmexAYZWvkVXAsPWgfg_5oSBYcFR")
    : null;
  var authUser = null;

  function renderStudentGate() {
    var wrap = document.querySelector(".section .wrap");
    if (!wrap) return;
    var gate = el("section", "student-gate");
    gate.id = "student-gate";
    gate.innerHTML = '<h2>Student Login / Register</h2><p>Free email + password login. No mobile OTP.</p><label for="student-name">Student Name</label><input id="student-name" type="text" maxlength="80" autocomplete="name" placeholder="Your full name"><label for="student-email">Email</label><input id="student-email" type="email" autocomplete="email" placeholder="you@example.com"><label for="student-password">Password</label><input id="student-password" type="password" minlength="8" autocomplete="current-password" placeholder="At least 8 characters"><div class="student-auth-actions"><button class="btn btn-primary" id="student-login" type="button">Login</button><button class="btn btn-outline" id="student-register" type="button">Create Free Account</button></div><p id="student-auth-status" role="status"></p><div id="student-history"></div>';
    var bar = document.getElementById("test-bar");
    wrap.insertBefore(gate, bar);
    var protectedNodes = [bar, document.getElementById("intro-note"), form, resultBox, reviewBox];
    protectedNodes.forEach(function(node){ if(node) node.hidden = true; });
    var nameInput=gate.querySelector("#student-name"), emailInput=gate.querySelector("#student-email"), passInput=gate.querySelector("#student-password"), status=gate.querySelector("#student-auth-status");
    function validate(){ if(!supabaseClient){status.textContent="Authentication service did not load. Refresh and try again.";return false;} if(!emailInput.value.trim() || passInput.value.length<8){status.textContent="Enter a valid email and a password of at least 8 characters.";return false;} return true; }
    function enter(user){
      authUser=user; student={id:user.id,name:(user.user_metadata&&user.user_metadata.full_name)||nameInput.value.trim()||user.email};
      protectedNodes.forEach(function(node){if(node)node.hidden=false;}); gate.hidden=true;
      renderStudentHistory(); startTimer();
    }
    gate.querySelector("#student-login").addEventListener("click",async function(){
      if(!validate())return; status.textContent="Signing in...";
      var result=await supabaseClient.auth.signInWithPassword({email:emailInput.value.trim(),password:passInput.value});
      if(result.error){status.textContent=result.error.message;return;} enter(result.data.user);
    });
    gate.querySelector("#student-register").addEventListener("click",async function(){
      if(!validate())return; if(!nameInput.value.trim()){status.textContent="Enter your name to register.";nameInput.focus();return;}
      status.textContent="Creating account...";
      var result=await supabaseClient.auth.signUp({email:emailInput.value.trim(),password:passInput.value,options:{data:{full_name:nameInput.value.trim()},emailRedirectTo:window.location.href}});
      if(result.error){status.textContent=result.error.message;return;}
      if(result.data.session && result.data.user){enter(result.data.user);}
      else {status.textContent="Account created. Check your email and confirm it, then return here and Login.";}
    });
    supabaseClient.auth.getSession().then(function(result){
      if(result.data.session) enter(result.data.session.user);
    });
  }

  async function renderStudentHistory() {
    var host=document.getElementById("student-history");
    if(!host || !authUser || !supabaseClient)return;
    host.textContent="Loading your test history...";
    var result=await supabaseClient.from("student_test_attempts").select("score,total,percent,correct,wrong,unattempted,submitted_at").eq("user_id",authUser.id).eq("test_id",TEST_ID).order("submitted_at",{ascending:true});
    host.textContent="";
    if(result.error){host.appendChild(el("p","","History could not load: "+result.error.message));return;}
    var attempts=result.data||[];
    host.appendChild(el("h3","","Your previous attempts"));
    host.appendChild(el("p","","Student: "+student.name+" · Total attempts: "+attempts.length));
    if(!attempts.length){host.appendChild(el("p","","No previous attempt for this test."));return;}
    var list=el("ol","student-attempt-list");
    attempts.forEach(function(item,index){list.appendChild(el("li","","Attempt "+(index+1)+" · "+formatNumber(Number(item.score))+"/"+item.total+" · Correct "+item.correct+" · Wrong "+item.wrong+" · "+formatDate(item.submitted_at)));});
    host.appendChild(list);
    var latest=attempts[attempts.length-1];
    host.appendChild(el("p","student-latest","Latest result: "+formatNumber(Number(latest.score))+" / "+latest.total+" ("+Math.round(Number(latest.percent))+"%)"));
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

    var currentStudent = student;
    var localSaved = saveScore({
      studentId: currentStudent ? currentStudent.id : "",
      studentName: currentStudent ? currentStudent.name : "",
      testId: TEST_ID, title: TITLE, score: score, total: TOTAL,
      percent: Math.round(percent * 10) / 10, correct: correct, wrong: wrong,
      skip: skip, answers: choices, date: new Date().toISOString()
    });
    saveStatus.textContent = "Saving result to your account...";
    if (supabaseClient && authUser) {
      supabaseClient.from("student_test_attempts").insert({
        user_id: authUser.id, student_name: currentStudent.name,
        test_id: TEST_ID, test_title: TITLE, score: score, total: TOTAL,
        percent: Math.round(percent * 100) / 100, correct: correct,
        wrong: wrong, unattempted: skip, answers: choices
      }).select("id").single().then(function(result){
        saveStatus.textContent = result.error
          ? "Cloud save failed: "+result.error.message+" · Local backup: "+(localSaved?"saved":"failed")
          : "Result saved to your account. Your previous attempts are preserved.";
        renderStudentHistory();
      });
    } else {
      saveStatus.textContent = "Not logged in — result was not saved to your account. "+(localSaved?"Local backup saved.":"Local save failed.");
    }

    if (auto) {
      introNote.textContent = "समय समाप्त हो गया — टेस्ट स्वयं जमा हो गया है। नीचे अपना स्कोर और समीक्षा देखें।";
      introNote.classList.add("note-green");
    }
    saveStatus.textContent = saved
      ? "परिणाम और प्रयास संख्या इस डिवाइस के ब्राउज़र में सहेज दी गई है।"
      : "इस ब्राउज़र में परिणाम सहेजा नहीं जा सका — स्कोर केवल इसी स्क्रीन पर दिख रहा है।";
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
