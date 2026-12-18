const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const scripts = [
  "assets/test.js",
  "assets/test-runner.js"
];

for (const path of scripts) {
  const source = fs.readFileSync(path, "utf8");

  test(path + " parses and exposes an accessible question navigator", () => {
    assert.doesNotThrow(() => new vm.Script(source, { filename: path }));
    assert.match(source, /function buildQuestionNavigator\(\)/);
    assert.match(source, /aria-label", "प्रश्न नेविगेशन"/);
    assert.match(source, /button\.type = "button"/);
    assert.match(source, /function scrollToElement\(element, block\)/);
    assert.match(source, /window\.matchMedia\("\(prefers-reduced-motion: reduce\)"\)/);
    assert.match(source, /behavior: reduceMotion \? "auto" : "smooth"/);
    assert.match(source, /scrollToElement\(target, "start"\)/);
    assert.match(source, /scrollToElement\(resultBox, "start"\)/);
    assert.match(source, /scrollToElement\(qList, "start"\)/);
  });

  test(path + " keeps question status synchronized with answers", () => {
    assert.match(source, /button\.classList\.toggle\("is-answered", answered\)/);
    assert.match(source, /उत्तर दिया गया/);
    assert.match(source, /उत्तर नहीं दिया/);
    assert.match(source, /buildQuestionNavigator\(\);/);
  });
}

test("question navigation has visible focus and answered-state styling", () => {
  const css = fs.readFileSync("assets/styles.css", "utf8");
  assert.match(css, /\.question-jump:focus-visible/);
  assert.match(css, /\.question-jump\.is-answered/);
  assert.match(css, /\.question-jump\s*\{[^}]*min-height:\s*44px/s);
});
