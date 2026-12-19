"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const source = fs.readFileSync(
  path.join(__dirname, "..", "assets", "app.js"),
  "utf8"
);

function loadNormalise() {
  const match = source.match(
    /function normalise\(text\)\s*\{[\s\S]*?\n  \}/
  );
  assert.ok(match, "production search normaliser should exist");
  return vm.runInNewContext("(" + match[0] + ")");
}

test("canonically equivalent Hindi text produces the same search key", () => {
  const normalise = loadNormalise();
  assert.equal(normalise("क़ानून"), normalise("क\u093cानून"));
});

test("normalisation preserves ordinary Hindi and English search matching", () => {
  const normalise = loadNormalise();
  assert.equal(normalise("  उत्तराखंड   नीति "), "उत्तराखंड नीति");
  assert.equal(normalise("RBI REPO RATE"), "rbi repo rate");
});

test("search normalisation remains safe for empty and null values", () => {
  const normalise = loadNormalise();
  assert.equal(normalise(""), "");
  assert.equal(normalise(null), "");
});

test("current-affairs search applies the same normaliser to query and digest text", () => {
  assert.match(source, /var query = normalise\(caSearch \? caSearch\.value : ""\)/);
  assert.match(source, /var haystack = normalise\(item\.getAttribute\("data-search"\) \|\| item\.textContent\)/);
});
