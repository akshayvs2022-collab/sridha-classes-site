const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");

const source = fs.readFileSync("assets/divisions.js", "utf8");

test("course workspace reads only the signed-in learner's lesson progress", () => {
  assert.match(source, /from\("lesson_progress"\)\.select\("lesson_id,status"\)\.eq\("user_id",user\.id\)/);
  assert.match(source, /\.in\("lesson_id",lessons\.data\.map\(x=>x\.id\)\)/);
});

test("course workspace displays a completion summary and per-lesson state", () => {
  assert.match(source, /completedCount\(\)\+" of "\+lessons\.data\.length\+" lessons completed"/);
  assert.match(source, /progress\[lesson\.id\]==="completed"\?"Completed":"Not completed"/);
  assert.match(source, /summary\.textContent=completedCount\(\)\+/);
});

test("completion remains an idempotent upsert and failures remain retryable", () => {
  assert.match(source, /from\("lesson_progress"\)\.upsert\(\{lesson_id:lesson\.id,user_id:user\.id,status:"completed"\}/);
  assert.match(source, /done\.disabled=false;\s*done\.textContent="Mark lesson complete"/);
});

test("progress status is announced to assistive technology", () => {
  assert.match(source, /summary\.setAttribute\("aria-live","polite"\)/);
  assert.match(source, /summary\.setAttribute\("aria-atomic","true"\)/);
  assert.match(source, /state\.setAttribute\("role","status"\)/);
});
