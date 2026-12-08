// Shared helpers for every app page: JSON fetch wrapper, CSRF, toasts, sidebar, logout.
window.App = (function () {
  function getCookie(name) {
    var m = document.cookie.match(new RegExp("(^| )" + name + "=([^;]+)"));
    return m ? decodeURIComponent(m[2]) : "";
  }

  // Calls the Django JSON API. Adds the CSRF token for POST/PUT/DELETE.
  function api(url, method, body) {
    var opts = {
      method: method || "GET",
      headers: { "Content-Type": "application/json", "X-CSRFToken": getCookie("csrftoken") },
      credentials: "same-origin"
    };
    if (body !== undefined) opts.body = JSON.stringify(body);
    return fetch("/api/" + url, opts).then(function (r) {
      return r.json().then(function (data) {
        if (r.status === 402) { window.location.href = "/app/billing/"; }
        if (!data.ok && r.status === 401) { window.location.href = "/login.html"; }
        return data;
      });
    });
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function toast(el, msg, ok) {
    el.className = "status " + (ok ? "ok" : "err");
    el.textContent = msg;
  }

  function fmtPKR(v) {
    return "PKR " + Number(v || 0).toLocaleString("en-PK", { minimumFractionDigits: 2 });
  }

  // Fills a <select> from an array of {id,label}
  function fillSelect(sel, items, placeholder) {
    sel.innerHTML = "";
    if (placeholder) sel.insertAdjacentHTML("beforeend", "<option value=''>" + esc(placeholder) + "</option>");
    items.forEach(function (it) {
      sel.insertAdjacentHTML("beforeend", "<option value='" + it.id + "'>" + esc(it.label) + "</option>");
    });
  }

  // Sidebar toggle for small screens + logout button
  document.addEventListener("DOMContentLoaded", function () {
    var t = document.getElementById("sideToggle");
    if (t) t.addEventListener("click", function () {
      document.getElementById("sidebar").classList.toggle("open");
    });
    var lo = document.getElementById("logoutBtn");
    if (lo) lo.addEventListener("click", function (e) {
      e.preventDefault();
      api("auth/logout/", "POST", {}).then(function () { window.location.href = "/login.html"; });
    });
  });

  return { api: api, esc: esc, toast: toast, fmtPKR: fmtPKR, fillSelect: fillSelect, getCookie: getCookie };
})();