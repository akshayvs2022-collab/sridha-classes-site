const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");

const html = fs.readFileSync("account.html", "utf8");
const signupStart = html.indexOf('document.getElementById("signup").addEventListener("click",async()=>{');
const signupEnd = html.indexOf('});document.getElementById("signout")', signupStart);
const signinStart = html.indexOf('f.addEventListener("submit",async e=>{');
const signinEnd = html.indexOf('});document.getElementById("signup")', signinStart);
const signup = html.slice(signupStart, signupEnd);
const signin = html.slice(signinStart, signinEnd);

test("sign-up validates required email and password before calling Supabase", () => {
  assert.notEqual(signupStart, -1, "sign-up handler exists");
  assert.ok(signup.includes("f.reportValidity()"));
  assert.ok(signup.indexOf("f.reportValidity()") < signup.indexOf("auth.signUp("));
});

test("sign-up uses new-password autofill semantics", () => {
  assert.ok(signup.includes('password.autocomplete="new-password"'));
});

test("sign-in uses current-password autofill semantics", () => {
  assert.notEqual(signinStart, -1, "sign-in handler exists");
  assert.ok(signin.includes('password.autocomplete="current-password"'));
});

test("password retains an eight-character minimum", () => {
  assert.ok(html.includes('name="password" type="password" minlength="8"'));
});
