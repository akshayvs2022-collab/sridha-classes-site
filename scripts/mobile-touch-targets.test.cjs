const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");

const css = fs.readFileSync("assets/styles.css", "utf8");

function ruleFor(selector) {
  const escaped = selector.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const pattern = String.raw`(?:^|\n)\s*${escaped}\s*\{([^}]*)\}`;
  const match = css.match(new RegExp(pattern, "m"));
  assert.ok(match, "Missing CSS rule for " + selector);
  return match[1];
}

function minHeight(selector) {
  const rule = ruleFor(selector);
  const match = rule.match(/(?:^|;)\s*min-height\s*:\s*(\d+)px\s*(?:;|$)/);
  return match ? Number(match[1]) : 0;
}

test("compact shared buttons retain a 44px minimum touch target", () => {
  assert.ok(minHeight(".btn-sm") >= 44);
});

test("small note actions retain a 44px minimum touch target", () => {
  for (const selector of [".ca-notes-link .btn", ".note-card-actions .btn"]) {
    assert.ok(minHeight(selector) >= 44, selector + " should be at least 44px tall");
  }
});

test("regular note actions are not reduced below 44px", () => {
  assert.ok(minHeight(".note-actions .btn") >= 44);
});
