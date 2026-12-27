"use strict";
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const root = process.cwd();
const dataFile = path.join(root, "assets/test-upsc-gs-15603.js");
const source = fs.readFileSync(dataFile, "utf8");
const context = { window: {} };
try { vm.runInNewContext(source, context, { timeout: 3000 }); }
catch (e) { throw new Error("Question JS parse failed: " + e.message); }
const questions = context.window.SRIDHA_UPSC_GS_15603;
if (!Array.isArray(questions) || !questions.length) throw new Error("Question array missing or empty.");
const seen = new Set();
questions.forEach((q, i) => {
  const n = i + 1;
  if (!q || typeof q.q !== "string" || !q.q.trim()) throw new Error("Q" + n + ": question text missing.");
  if (!Array.isArray(q.options) || q.options.length !== 4 || q.options.some(v => typeof v !== "string" || !v.trim())) throw new Error("Q" + n + ": four non-empty options required.");
  if (!Number.isInteger(q.answer) || q.answer < 0 || q.answer > 3) throw new Error("Q" + n + ": answer index must be 0–3.");
  if (typeof q.explanation !== "string" || !q.explanation.trim()) throw new Error("Q" + n + ": explanation missing.");
  const id = q.id == null ? String(n) : String(q.id);
  if (seen.has(id)) throw new Error("Duplicate question id: " + id);
  seen.add(id);
});
console.log("PASS: " + questions.length + " questions; each has four options, answer and explanation.");
