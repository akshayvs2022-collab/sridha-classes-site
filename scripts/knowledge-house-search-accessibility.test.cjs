const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const assert = require("node:assert/strict");
const html = fs.readFileSync(path.join(__dirname, "..", "knowledge-house.html"), "utf8");

test("search result count is a polite atomic status region", () => {
  assert.match(html, /id="domainStatus"[^>]*role="status"[^>]*aria-live="polite"[^>]*aria-atomic="true"/);
});

test("all five category filters expose their initial pressed state and controlled grid", () => {
  const buttons = [...html.matchAll(/<button class="filter[^"]*" data-filter="([^"]+)"([^>]*)>/g)];
  assert.equal(buttons.length, 5);
  assert.match(buttons[0][2], /aria-pressed="true"/);
  for (const button of buttons) {
    assert.match(button[2], /aria-controls="domainGrid"/);
  }
  for (const button of buttons.slice(1)) {
    assert.match(button[2], /aria-pressed="false"/);
  }
});

test("filter interaction keeps visual and accessible selected states synchronized", () => {
  assert.match(html, /other\.setAttribute\('aria-pressed',String\(selected\)\)/);
  assert.match(html, /other\.classList\.toggle\('active',selected\)/);
});

test("search announces result counts and provides an empty-result message", () => {
  assert.match(html, /status\.textContent=count/);
  assert.match(html, /No matching domains\. Try another search or choose All domains\./);
  assert.match(html, /empty\.textContent='No matching domain found\. Try another search\.'/);
});

test("search navigation respects reduced-motion preferences", () => {
  assert.match(html, /prefers-reduced-motion: reduce/);
});
