// ciconstruct.com — menu toggle, current-page marker and the contact form.
// The form posts to the project-intelligence platform's public `submit_contact` function when
// assets/config.js provides the Supabase URL and anon key (set at deploy time from repository
// variables); otherwise it falls back to a pre-filled e-mail to the two inboxes.
(function () {
  "use strict";
  var btn = document.querySelector(".menu-btn"), nav = document.querySelector(".nav");
  if (btn && nav) btn.addEventListener("click", function () {
    var open = nav.classList.toggle("open"); btn.setAttribute("aria-expanded", open ? "true" : "false");
  });
  var here = location.pathname.replace(/index\.html$/, "");
  document.querySelectorAll(".nav a").forEach(function (a) {
    var p = a.getAttribute("href").replace(/index\.html$/, "");
    if (p === here || (p !== "/" && here.indexOf(p) === 0)) a.setAttribute("aria-current", "page");
  });
  var form = document.querySelector("form.contact");
  if (!form) return;
  var status = form.querySelector(".status");
  var cfg = window.CIC_CONFIG || {};
  var TO = "brendan@ciconstruct.com,drew@ciconstruct.com";
  function val(n) { var el = form.elements[n]; return el ? String(el.value || "").trim() : ""; }
  function mailto() {
    var body = ["Name: " + val("name"), "Company: " + val("company"), "E-mail: " + val("email"), "Phone: " + val("phone"),
      "Regarding: " + val("kind"), "", val("message")].join("\n");
    return "mailto:" + TO + "?subject=" + encodeURIComponent("Website inquiry: " + val("kind")) + "&body=" + encodeURIComponent(body);
  }
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (val("website")) { status.textContent = "Thank you."; return; }           // honeypot: bots fill the hidden field
    if (!val("name") || !val("email") || !val("message")) { status.className = "status bad"; status.textContent = "Please add your name, e-mail and a message."; return; }
    if (!cfg.supabaseUrl || !cfg.supabaseAnonKey) { location.href = mailto(); return; }
    status.className = "status"; status.textContent = "Sending…";
    var submit = form.querySelector("button[type=submit]"); submit.disabled = true;
    fetch(cfg.supabaseUrl.replace(/\/$/, "") + "/rest/v1/rpc/submit_contact", {
      method: "POST",
      headers: { "Content-Type": "application/json", "apikey": cfg.supabaseAnonKey, "Authorization": "Bearer " + cfg.supabaseAnonKey },
      body: JSON.stringify({ p_name: val("name"), p_company: val("company"), p_email: val("email"), p_phone: val("phone"),
        p_kind: val("kind"), p_message: val("message"), p_page: location.pathname })
    }).then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function () { status.className = "status ok"; status.textContent = "Thank you. We have your message and will reply from a ciconstruct.com address."; form.reset(); })
      .catch(function () { status.className = "status bad"; status.innerHTML = "We could not send that just now. "; var a = document.createElement("a"); a.href = mailto(); a.textContent = "Send it by e-mail instead."; status.appendChild(a); })
      .finally(function () { submit.disabled = false; });
  });
})();
