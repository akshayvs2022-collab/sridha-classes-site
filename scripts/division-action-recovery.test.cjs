"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const source = fs.readFileSync(path.join(__dirname, "..", "assets", "divisions.js"), "utf8");

test("division actions use a shared busy-state recovery helper", () => {
  assert.match(source, /function runBusy\(button,task\)/);
  assert.match(source, /\.catch\(function\(e\)\{status\(e&&e\.message\?e\.message:/);
  assert.match(source, /\.finally\(function\(\)\{button\.disabled=false;\}\)/);
});

test("enrolment and lesson completion restore controls after rejected requests", () => {
  assert.match(source, /runBusy\(btn,async function\(\)\{var x=await p\.client\.from\("course_enrollments"\)/);
  assert.match(source, /runBusy\(done,async function\(\)\{var saved=await p\.client\.from\("lesson_progress"\)/);
});

test("research, community and saved-question submissions restore controls after rejected requests", () => {
  assert.match(source, /runBusy\(submit,async function\(\)\{var data=Object\.fromEntries\(new FormData\(form\)\);var r=await p\.client\.from\("research_submissions"\)/);
  assert.match(source, /runBusy\(b,async function\(\)\{var data=Object\.fromEntries\(new FormData\(form\)\);var r=await p\.client\.from\("community_posts"\)/);
  assert.match(source, /runBusy\(b,async function\(\)\{var data=Object\.fromEntries\(new FormData\(form\)\);var s=await p\.client\.from\("ai_learning_sessions"\)/);
});
