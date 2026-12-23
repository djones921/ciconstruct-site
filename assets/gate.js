/* Private preview while the site is offline. Five quick clicks on the logo ask for the password; the pages are
   stored encrypted in /assets/preview/ and are decrypted here, in the browser. Removed when the site goes live. */
(function () {
  "use strict";
  var SALT = "5f0c9a41d27e83b6a4c1e09d7732fb18", ITER = 600000, STORE = "cic-preview-key";
  var root = document.documentElement;
  function hex(h) { var a = new Uint8Array(h.length / 2); for (var i = 0; i < a.length; i++) a[i] = parseInt(h.substr(i * 2, 2), 16); return a; }
  function b64(buf) { return btoa(String.fromCharCode.apply(null, new Uint8Array(buf))); }
  function unb64(s) { return Uint8Array.from(atob(s), function (c) { return c.charCodeAt(0); }); }
  function pageName() {
    var p = location.pathname.replace(/^\/+/, "").replace(/\.html$/, "");
    if (p === "" || /\/$/.test(p)) p += "index";
    return /^[a-z0-9\-\/]+$/.test(p) ? p : "404";
  }
  function saved() { try { return sessionStorage.getItem(STORE); } catch (e) { return null; } }
  function keyFromPassword(pw) {
    return crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveBits"]).then(function (k) {
      return crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: hex(SALT), iterations: ITER }, k, 256);
    });
  }
  function open(raw) {
    function get(name) { return fetch("/assets/preview/" + name + ".bin", { cache: "no-store" }); }
    return get(pageName()).then(function (r) { return r.ok ? r : get("404"); }).then(function (r) {
      if (!r.ok) throw new Error("missing");
      return r.arrayBuffer();
    }).then(function (buf) {
      return crypto.subtle.importKey("raw", raw, "AES-GCM", false, ["decrypt"]).then(function (k) {
        return crypto.subtle.decrypt({ name: "AES-GCM", iv: new Uint8Array(buf, 0, 12) }, k, new Uint8Array(buf, 12));
      });
    }).then(function (plain) {
      var html = new TextDecoder().decode(plain);
      document.open(); document.write(html); document.close();
    });
  }
  var have = saved();
  if (have && window.crypto && crypto.subtle) {
    root.classList.add("cic-unlocking");
    open(unb64(have)).catch(function () {
      try { sessionStorage.removeItem(STORE); } catch (e) {}
      root.classList.remove("cic-unlocking");
    });
  }
  document.addEventListener("DOMContentLoaded", function () {
    var logo = document.querySelector("main img"), main = document.querySelector("main");
    if (!logo || !main) return;
    var clicks = [];
    logo.addEventListener("click", function () {
      var now = Date.now();
      clicks = clicks.filter(function (t) { return now - t < 3000; });
      clicks.push(now);
      if (clicks.length >= 5 && !document.querySelector(".cic-gate")) show();
    });
    function show() {
      var form = document.createElement("form"), input = document.createElement("input"), btn = document.createElement("button"), msg = document.createElement("div");
      form.className = "cic-gate"; msg.className = "cic-gate-msg"; msg.setAttribute("role", "status");
      input.type = "password"; input.setAttribute("aria-label", "Password"); input.autocomplete = "current-password";
      btn.type = "submit"; btn.textContent = "Open";
      form.appendChild(input); form.appendChild(btn);
      var small = main.querySelector("small");
      main.insertBefore(form, small); main.insertBefore(msg, small);
      input.focus();
      form.addEventListener("submit", function (ev) {
        ev.preventDefault();
        if (!input.value) return;
        if (!(window.crypto && crypto.subtle)) { msg.textContent = "This browser cannot open the preview."; return; }
        btn.disabled = true; msg.textContent = "Checking…";
        keyFromPassword(input.value).then(function (raw) {
          return open(raw).then(function () { try { sessionStorage.setItem(STORE, b64(raw)); } catch (e) {} });
        }).catch(function () { btn.disabled = false; msg.textContent = "Not recognised."; input.select(); });
      });
    }
  });
})();
