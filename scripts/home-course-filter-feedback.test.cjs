const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const html = fs.readFileSync(path.join(root, "index.html"), "utf8");
const app = fs.readFileSync(path.join(root, "assets/app.js"), "utf8");

test("course filter has a polite atomic status region", () => {
  assert.match(html, /id="course-filter-count"[^>]*role="status"[^>]*aria-live="polite"[^>]*aria-atomic="true"/);
});

test("each course filter controls the course list", () => {
  assert.equal((html.match(/data-course-filter="[^"]+" aria-controls="course-list"/g) || []).length, 3);
  assert.match(html, /class="grid grid-2" id="course-list"/);
});

test("filter updates the visible course count", () => {
  assert.match(app, /var courseFilterCount = document\.getElementById\("course-filter-count"\)/);
  assert.match(app, /visible === 0 \? "कोई कोर्स नहीं मिला" : visible \+ " कोर्स दिखाए जा रहे हैं"/);
});

test("initial course count is synchronized when filters initialize", () => {
  assert.match(app, /if \(courseChips\.length && courseCards\.length\) \{\s*applyCourseFilter\("all"\);/);
});
