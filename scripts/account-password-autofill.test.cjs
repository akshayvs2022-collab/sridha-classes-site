const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");

const html = fs.readFileSync("account.html", "utf8");
const signup = html.match(/document\\.getElementById\\("signup"\\)\\.addEventListener\\("click",async\\(\\)=>\\{([\\s\\S]*?)\\}\\);/);
const signin = html.match(/f\\.addEventListener\\("submit",async e=>\\{([\\s\\S]*?)\\}\\);/);

test("sign-up validates required email and password before calling Supabase", () => {
  assert.ok(signup, "sign-up handler exists");
  const handler = signup[1];
  assert.match(handler, /f\\.reportValidity\\(\\)/);
  assert.ok(handler.indexOf("f.reportValidity()") < handler.indexOf("auth.signUp("));
});

test("sign-up uses new-password autofill semantics", () => {
  assert.ok(signup);
  assert.match(signup[1], /password\\.autocomplete="new-password"/);
});

test("sign-in uses current-password autofill semantics", () => {
  assert.ok(signin);
  assert.match(signin[1], /password\\.autocomplete="current-password"/);
});

test("password retains an eight-character minimum", () => {
  assert.match(html, /name="password"[^>]*minlength="8"/);
});
