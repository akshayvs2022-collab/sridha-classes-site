/* ==========================================================================
   SRIDHA CLASSES — test series engine (vanilla JS, no dependencies)
   Used by: test-current-affairs-2026-12-07.html (runner)
            test-series.html (best-score display)
   ========================================================================== */
(function () {
  "use strict";

  var STORAGE_KEY = "sridha_test_scores";
  var LETTERS = ["A", "B", "C", "D"];

  /* ------------------------------------------------------------------ */
  /* Test data — facts taken from the weekly digest 30 Nov – 7 Dec 2026  */
  /* ------------------------------------------------------------------ */

  var TEST = {
    id: "ca-2026-12-07",
    title: "करेंट अफेयर्स टेस्ट — 30 नवंबर–7 दिसंबर 2026",
    total: 20,
    minutes: 20,
    questions: [
      {
        q: "संसद द्वारा पारित परिसीमन पैकेज के अनुसार लोकसभा की सीटें 543 से बढ़ाकर अधिकतम कितनी होंगी?",
        options: ["750", "800", "850", "888"],
        answer: 2,
        explain: "पैकेज में लोकसभा सीटें 543 से बढ़ाकर अधिकतम 850 करने का प्रावधान है।"
      },
      {
        q: "पारित संविधान संशोधन विधेयक में महिलाओं के लिए कितने प्रतिशत सीटें आरक्षित करने का प्रावधान है?",
        options: ["25%", "33%", "40%", "50%"],
        answer: 1,
        explain: "विधेयक में 33% महिला आरक्षण का प्रावधान है — लगभग एक-तिहाई सीटें महिलाओं के लिए।"
      },
      {
        q: "राज्यसभा में इस पैकेज के पक्ष में कुल कितने सदस्यों ने मत दिया?",
        options: ["145", "163", "177", "203"],
        answer: 2,
        explain: "242 सदस्यों वाली राज्यसभा में 177 सदस्य पक्ष में थे — दो-तिहाई विशेष बहुमत।"
      },
      {
        q: "संविधान संशोधन लागू होने की प्रक्रिया में कम से कम कितने राज्यों का अनुसमर्थन आवश्यक है?",
        options: ["सभी 28 राज्य", "14 राज्य", "10 राज्य", "7 राज्य"],
        answer: 1,
        explain: "कम से कम आधे राज्यों (28 में से 14) का अनुसमर्थन आवश्यक है, फिर राष्ट्रपति की स्वीकृति।"
      },
      {
        q: "चुनाव आयुक्त (नियुक्ति) अधिनियम किस वर्ष का है, जिसे सुप्रीम कोर्ट की संविधान पीठ में चुनौती दी गई?",
        options: ["2019", "2021", "2023", "2025"],
        answer: 2,
        explain: "चुनाव आयुक्त (नियुक्ति) अधिनियम, 2023 को चुनौती देने वाली याचिकाओं पर 5 न्यायाधीशों की संविधान पीठ सुनवाई कर रही है।"
      },
      {
        q: "भारत के मुख्य चुनाव आयुक्त (CEC) कौन हैं, जिनकी नियुक्ति पर सुप्रीम कोर्ट ने केंद्र और ECI को नोटिस जारी किया?",
        options: ["राजीव कुमार", "ज्ञानेश कुमार", "सुशील चंद्रा", "अनूप बरनवाल"],
        answer: 1,
        explain: "CEC ज्ञानेश कुमार तथा दो चुनाव आयुक्तों की नियुक्ति पर नोटिस जारी हुआ; संदर्भ अनुच्छेद 324 का है।"
      },
      {
        q: "DGP की नियुक्ति के संबंध में सुप्रीम कोर्ट ने कितने वर्ष की सेवा (Level-16) वाले अधिकारियों पर विचार करने का निर्देश दिया?",
        options: ["25 वर्ष", "28 वर्ष", "30 वर्ष", "32 वर्ष"],
        answer: 3,
        explain: "32 वर्ष की सेवा (Level-16) वाले अधिकारियों पर UPSC की एम्पैनलमेंट कमेटी विचार करेगी, उसके बाद Level-15 के अधिकारी।"
      },
      {
        q: "RBI ने रेपो दर कितने बेसिस पॉइंट बढ़ाकर 6.00% की?",
        options: ["25 बेसिस पॉइंट", "40 बेसिस पॉइंट", "50 बेसिस पॉइंट", "75 बेसिस पॉइंट"],
        answer: 2,
        explain: "रेपो दर 5.50% से 50 बेसिस पॉइंट बढ़ाकर 6.00% की गई — चार वर्षों में पहली 50 bps बढ़ोतरी।"
      },
      {
        q: "RBI के वर्तमान गवर्नर कौन हैं?",
        options: ["शक्तिकांत दास", "संजय मल्होत्रा", "उर्जित पटेल", "रघुराम राजन"],
        answer: 1,
        explain: "डाइजेस्ट के अनुसार RBI गवर्नर संजय मल्होत्रा हैं।"
      },
      {
        q: "RBI का महँगाई (मुद्रास्फीति) लक्ष्य क्या है?",
        options: ["2% ± 1%", "4% ± 2%", "5% ± 1%", "6% ± 2%"],
        answer: 1,
        explain: "महँगाई लक्ष्य 4% ± 2% है; खुदरा महँगाई 6% की सहनशीलता सीमा से ऊपर रहने के कारण दर बढ़ाई गई।"
      },
      {
        q: "UNDP मानव विकास रिपोर्ट 2026 में 193 देशों में भारत का रैंक क्या है?",
        options: ["117", "127", "137", "147"],
        answer: 1,
        explain: "भारत की रैंक 127/193 है और वह पहली बार 'उच्च मानव विकास' श्रेणी में पहुँचा है।"
      },
      {
        q: "इसी रिपोर्ट में भारत का मानव विकास सूचकांक (HDI) मान कितना है?",
        options: ["0.632", "0.685", "0.700", "0.750"],
        answer: 2,
        explain: "भारत का HDI 0.700 है; 2015 में यह 0.632 था — लगभग 11% की वृद्धि।"
      },
      {
        q: "मानव विकास रिपोर्ट 2026 का शीर्षक क्या है?",
        options: ["Thriving Together", "Human Development for All", "Beyond Boundaries", "Shared Futures"],
        answer: 0,
        explain: "रिपोर्ट का शीर्षक 'Thriving Together' है और यह 1 दिसंबर 2026 को जारी हुई।"
      },
      {
        q: "मानव विकास सूचकांक 2026 में प्रथम स्थान पर कौन-सा देश है?",
        options: ["नॉर्वे", "आइसलैंड", "स्विट्ज़रलैंड", "डेनमार्क"],
        answer: 1,
        explain: "प्रथम स्थान आइसलैंड का है और द्वितीय स्थान नॉर्वे का।"
      },
      {
        q: "उत्तराखंड सरकार ने महिलाओं की आर्थिक आत्मनिर्भरता के लिए किस योजना को स्वीकृति दी है?",
        options: ["बैणी-भूली योजना", "मौन पालन योजना", "लखपति दीदी योजना", "मातृ शक्ति योजना"],
        answer: 0,
        explain: "बैणी-भूली योजना महिलाओं की आर्थिक आत्मनिर्भरता के लिए स्वीकृत की गई; लखपति दीदी योजना से लगभग 3.5 लाख महिलाएँ जुड़ी हैं।"
      },
      {
        q: "मुख्यमंत्री ने 3 दिसंबर को राज्य की मधुमक्खी पालन नीति का किस नाम से शुभारंभ किया?",
        options: ["मधु पालन", "मौन पालन", "पराग मित्र", "मक्खी पालन"],
        answer: 1,
        explain: "'मौन पालन' नीति का उद्देश्य कृषि आय बढ़ाना और बागवानी को मजबूत करना है।"
      },
      {
        q: "जनजातीय क्षेत्रों में बुनियादी ढाँचे के विकास के लिए निधि बढ़ाकर कितनी करने का निर्णय हुआ?",
        options: ["₹10 करोड़", "₹15 करोड़", "₹25 करोड़", "₹50 करोड़"],
        answer: 2,
        explain: "1 दिसंबर को जनजातीय क्षेत्र की बुनियादी ढाँचा निधि ₹25 करोड़ करने का निर्णय हुआ।"
      },
      {
        q: "UKSSSC ने ग्रेजुएट लेवल Group C के कितने पदों की भर्ती निकाली है?",
        options: ["193 पद", "243 पद", "293 पद", "393 पद"],
        answer: 2,
        explain: "293 ग्रेजुएट लेवल Group C पदों के लिए आवेदन 11 दिसंबर से 10 जनवरी तक हैं।"
      },
      {
        q: "नौवें टाइम्स ऑफ इंडिया स्पोर्ट्स अवार्ड्स (TOISA 2026) का आयोजन कहाँ हुआ?",
        options: ["देहरादून", "हल्द्वानी", "नैनीताल", "ऋषिकेश"],
        answer: 0,
        explain: "6 दिसंबर को देहरादून में 9वें TOISA का आयोजन हुआ, जिसकी मेजबानी उत्तराखंड सरकार ने की।"
      },
      {
        q: "भारत–नेपाल संयुक्त वक्तव्य में किस वर्ष की शांति एवं मैत्री संधि का उल्लेख पहली बार हुआ?",
        options: ["1920", "1947", "1950", "1962"],
        answer: 2,
        explain: "'विकसित भारत और समुन्नत नेपाल' वक्तव्य में 1950 की शांति एवं मैत्री संधि, सीमा विवाद और सीमा सुरक्षा पहली बार दर्ज हुए।"
      }
    ]
  };

  /* ------------------------------------------------------------------ */
  /* Small helpers                                                       */
  /* ------------------------------------------------------------------ */

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (typeof text === "string") node.textContent = text;
    return node;
  }

  function scrollToElement(element, block) {
    if (!element || typeof element.scrollIntoView !== "function") return;
    var reduceMotion = window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    element.scrollIntoView({
      behavior: reduceMotion ? "auto" : "smooth",
      block: block || "start"
    });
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
      if (list.length > 100) list = list.slice(list.length - 100);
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
  /* Hub page: best-score display                                        */
  /* ------------------------------------------------------------------ */

  var bestEl = document.getElementById("best-score");
  if (bestEl && !document.getElementById("test-form")) {
    var best = bestFor(TEST.id);
    if (best) {
      bestEl.textContent =
        "आपका सर्वश्रेष्ठ स्कोर: " + formatNumber(best.score) + " / " + formatNumber(best.total) +
        " (" + Math.round(best.percent) + "%) · " + formatDate(best.date);
      bestEl.classList.add("has-score");
    } else {
      bestEl.textContent = "अभी तक कोई स्कोर दर्ज नहीं — पहला प्रयास आपका सर्वश्रेष्ठ बनेगा।";
    }
  }

  /* ------------------------------------------------------------------ */
  /* Runner page                                                         */
  /* ------------------------------------------------------------------ */

  var form = document.getElementById("test-form");
  if (!form) return;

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

  var questionButtons = [];

  function buildQuestionNavigator() {
    var testBar = document.getElementById("test-bar");
    if (!testBar || !testBar.parentNode) return;

    var nav = el("nav", "question-navigator");
    nav.setAttribute("aria-label", "प्रश्न नेविगेशन");
    var help = el("p", "question-navigator-help", "किसी भी प्रश्न पर सीधे जाने के लिए उसका नंबर चुनें।");
    var grid = el("div", "question-navigator-grid");
    grid.setAttribute("role", "group");
    grid.setAttribute("aria-label", "प्रश्न चुनें");

    for (var index = 0; index < TOTAL; index += 1) {
      (function (questionIndex) {
        var button = el("button", "question-jump", String(questionIndex + 1));
        button.type = "button";
        button.setAttribute("aria-label", "प्रश्न " + (questionIndex + 1) + " पर जाएँ — उत्तर नहीं दिया");
        button.addEventListener("click", function () {
          var target = document.getElementById("q-" + (questionIndex + 1));
          if (!target) return;
          target.focus();
          scrollToElement(target, "start");
        });
        questionButtons.push(button);
        grid.appendChild(button);
      })(index);
    }

    nav.appendChild(help);
    nav.appendChild(grid);
    testBar.parentNode.insertBefore(nav, introNote || testBar.nextSibling);
  }


  var TOTAL = TEST.questions.length;
  var LIMIT = TEST.minutes * 60;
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
    TEST.questions.forEach(function (item, index) {
      var block = el("article", "q-block");
      block.setAttribute("id", "q-" + (index + 1));
      block.setAttribute("tabindex", "-1");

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
    questionButtons.forEach(function (button, index) {
      var answered = selectedIndex(index) !== -1;
      button.classList.toggle("is-answered", answered);
      button.setAttribute(
        "aria-label",
        "प्रश्न " + (index + 1) + " पर जाएँ — " + (answered ? "उत्तर दिया गया" : "उत्तर नहीं दिया")
      );
    });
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
    TEST.questions.forEach(function (item, index) {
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
    TEST.questions.forEach(function (item, index) {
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
      explain.appendChild(document.createTextNode(item.explain));
      card.appendChild(explain);

      reviewList.appendChild(card);
    });
  }

  function verdictFor(percent) {
    if (percent >= 85) return "शानदार! तैयारी मज़बूत है — अगली बार पूरे 20 प्रयास करें।";
    if (percent >= 60) return "अच्छा प्रयास। गलत प्रश्नों की व्याख्या पढ़कर अगली बार सुधार करें।";
    if (percent >= 35) return "ठीक शुरुआत। डाइजेस्ट दोबारा पढ़ें और कमज़ोर टॉपिक दोहराएँ।";
    return "चिंता न करें — डाइजेस्ट पढ़कर दोबारा टेस्ट दें, स्कोर तेज़ी से सुधरेगा।";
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
      else if (picked === TEST.questions[i].answer) correct += 1;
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

    var saved = saveScore({
      testId: TEST.id,
      score: score,
      total: TOTAL,
      percent: Math.round(percent * 10) / 10,
      date: new Date().toISOString()
    });

    if (auto) {
      introNote.textContent = "समय समाप्त हो गया — टेस्ट स्वयं जमा हो गया है। नीचे अपना स्कोर और समीक्षा देखें।";
      introNote.classList.add("note-green");
    }
    saveStatus.textContent = saved
      ? "स्कोर इस ब्राउज़र में सहेज लिया गया है।"
      : "इस ब्राउज़र में स्कोर सहेजा नहीं जा सका (स्टोरेज बंद है) — स्कोर केवल इसी स्क्रीन पर दिख रहा है।";

    if (typeof resultBox.scrollIntoView === "function") {
      scrollToElement(resultBox, "start");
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
    introNote.textContent = "एक ही पेज पर सभी प्रश्न हैं — जितने चाहें क्रम में हल करें। समय पूरा होने पर टेस्ट स्वयं जमा हो जाएगा। नीचे स्क्रॉल करके प्रश्न देखें, और अंत में 'टेस्ट जमा करें' दबाएँ।";
    introNote.classList.remove("note-green");
    updateProgress();
    startTimer();
    if (typeof qList.scrollIntoView === "function") {
      scrollToElement(qList, "start");
    }
  }

  buildPaper();
  buildQuestionNavigator();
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
