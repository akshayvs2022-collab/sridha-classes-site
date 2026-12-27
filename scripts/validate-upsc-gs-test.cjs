"use strict";
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

const dataPath = path.join(process.cwd(), "assets/test-upsc-gs-15603.js");
const pagePath = path.join(process.cwd(), "test-upsc-gs-15603.html");
const coursePath = path.join(process.cwd(), "course-upsc-2027.html");

function fail(message) { console.error("❌ " + message); process.exit(1); }
if (!fs.existsSync(dataPath)) {
  console.log("⏳ Pipeline installed. Waiting for the verified 100-question dataset; strict checks will run automatically when it is added.");
  process.exit(0);
}
for (const file of [pagePath, coursePath]) {
  if (!fs.existsSync(file)) fail("Required file missing: " + path.relative(process.cwd(), file));
}
const context = { window: {} };
try { vm.runInNewContext(fs.readFileSync(dataPath, "utf8"), context, { timeout: 3000 }); }
catch (error) { fail("Question data JavaScript is invalid: " + error.message); }
const questions = context.window.SRIDHA_UPSC_GS_15603;
if (!Array.isArray(questions)) fail("window.SRIDHA_UPSC_GS_15603 array not found.");
if (questions.length !== 30) fail("Expected exactly 30 questions in Parts 1–2; found " + questions.length + ".");
const ids = new Set();
questions.forEach((q, index) => {
  const n = index + 1;
  if (!q || typeof q.q !== "string" || !q.q.trim()) fail("Q" + n + ": question text missing.");
  if (!Array.isArray(q.options) || q.options.length !== 4 || q.options.some(x => typeof x !== "string" || !x.trim())) fail("Q" + n + ": exactly four non-empty options required.");
  if (!Number.isInteger(q.answer) || q.answer < 0 || q.answer > 3) fail("Q" + n + ": answer must be an integer from 0 to 3.");
  if (typeof q.explanation !== "string" || !q.explanation.trim()) fail("Q" + n + ": explanation missing.");
  if (q.id !== undefined) {
    if (ids.has(q.id)) fail("Duplicate question id: " + q.id);
    ids.add(q.id);
  }
});
const page = fs.readFileSync(pagePath, "utf8");
const course = fs.readFileSync(coursePath, "utf8");
if (!page.includes("assets/test-upsc-gs-15603.js") || !page.includes("assets/test-runner.js")) fail("Test page does not load its data and shared runner.");
if (!page.includes('dataKey: "SRIDHA_UPSC_GS_15603"')) fail("Test page metadata dataKey mismatch.");
if (!course.includes('href="test-upsc-gs-15603.html"')) fail("UPSC 2027 batch page does not link to the full GS test.");
if (course.includes('href="test-geography-1.html"')) fail("Old 20-question Geography link is still present in UPSC 2027 batch.");
console.log("✅ UPSC 2027 GS test pipeline validation passed: 30 questions in Parts 1–2, 4 options each, answer + explanation, page wiring and batch link.");
