"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const source = fs.readFileSync(
  path.join(__dirname, "..", "assets", "test.js"),
  "utf8"
);

function loadSecondsRemaining() {
  const match = source.match(
    /function secondsRemaining\\(deadline, now\\)\\s*\\{[\\s\\S]*?\\n  \\}/
  );
  assert.ok(match, "production countdown helper should exist");
  return vm.runInNewContext("(" + match[0] + ")");
}

test("countdown rounds up while a second is still in progress", () => {
  const secondsRemaining = loadSecondsRemaining();
  assert.equal(secondsRemaining(20_000, 19_001), 1);
  assert.equal(secondsRemaining(20_000, 19_000), 1);
});

test("countdown reaches zero exactly at the deadline", () => {
  const secondsRemaining = loadSecondsRemaining();
  assert.equal(secondsRemaining(20_000, 20_000), 0);
});

test("countdown never becomes negative after the deadline", () => {
  const secondsRemaining = loadSecondsRemaining();
  assert.equal(secondsRemaining(20_000, 25_000), 0);
});

test("timer derives remaining time from a fixed deadline, not interval ticks", () => {
  assert.match(source, /deadlineAt = Date\\.now\\(\\) \\+ LIMIT \\* 1000/);
  assert.match(source, /secondsRemaining\\(deadlineAt, Date\\.now\\(\\)\\)/);
  assert.match(source, /window\\.setInterval\\(updateTimer, 1000\\)/);
  assert.doesNotMatch(source, /remaining -= 1/);
});

test("returning to the tab immediately refreshes the timer", () => {
  assert.match(
    source,
    /document\\.addEventListener\\("visibilitychange",[\\s\\S]*?if \\(!document\\.hidden\\) updateTimer\\(\\)/
  );
});

test("manual and automatic submission clear the active deadline", () => {
  assert.match(source, /deadlineAt = null;\\s*\\n\\s*var choices = \\[\\]/);
  assert.match(source, /deadlineAt = null;\\s*\\n\\s*submitTest\\(true\\)/);
});
