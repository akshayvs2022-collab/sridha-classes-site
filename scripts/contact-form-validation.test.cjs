const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const html = fs.readFileSync(path.join(__dirname, "..", "contact.html"), "utf8");
const formMatch = html.match(/<form\b[^>]*id="enquiry-form"[^>]*>([\s\S]*?)<\/form>/i);

test("enquiry form uses native browser constraint validation", () => {
  assert.ok(formMatch, "enquiry form should exist");
  assert.doesNotMatch(formMatch[0], /\bnovalidate\b/i);
});

test("required name field rejects empty and whitespace-only values", () => {
  assert.match(formMatch[1], /<input\b[^>]*id="enq-name"[^>]*\brequired\b/i);
  assert.match(formMatch[1], /pattern="\\.\\*\\\\S\\.\\*"/);
  assert.match(formMatch[1], /title="कृपया अपना नाम लिखें/);
});

test("name input remains associated with its visible label", () => {
  assert.match(formMatch[1], /<label\b[^>]*for="enq-name"/);
  assert.match(formMatch[1], /id="enq-name"[^>]*autocomplete="name"/);
});

test("exam and optional message fields retain their existing controls", () => {
  assert.match(formMatch[1], /id="enq-exam"/);
  assert.match(formMatch[1], /id="enq-message"/);
  assert.match(formMatch[1], /आपका प्रश्न \(वैकल्पिक\)/);
});

test("form continues to submit through the existing WhatsApp handler", () => {
  const app = fs.readFileSync(path.join(__dirname, "..", "assets", "app.js"), "utf8");
  assert.match(app, /form\.addEventListener\("submit"/);
  assert.match(app, /event\.preventDefault\(\)/);
  assert.match(app, /encodeURIComponent\(lines\.join\("\\n"\)\)/);
  assert.match(app, /https:\/\/wa\.me\/917454840610/);
});
