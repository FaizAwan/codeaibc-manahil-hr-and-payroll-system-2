// Super admin panel: tenants, payments and plans, all via AJAX/JSON.
(function () {
  var tRows = document.getElementById("tenantRows");
  var pRows = document.getElementById("payRows");
  var planRows = document.getElementById("planRows");
  var tSearch = document.getElementById("tSearch");

  function api(url, method, body) {
    return fetch("/api/super/" + url, {
      method: method || "GET",
      headers: { "Content-Type": "application/json", "X-CSRFToken": App.getCookie("csrftoken") },
      credentials: "same-origin",
      body: body ? JSON.stringify(body) : undefined
    }).then(function (r) { return r.json(); });
  }

  function loadTenants() {
    api("tenants/?q=" + encodeURIComponent(tSearch.value)).then(function (d) {
      tRows.innerHTML = d.items.map(function (t) {
        return "<tr><td>" + App.esc(t.name) + "</td><td>" + t.users + "</td><td>" + t.employees +
          "</td><td>" + (t.paid ? "<span class='role-chip'>paid</span>" : "<span class='muted'>" + App.esc(t.sub_status) + "</span>") +
          "</td><td>" + App.esc(t.sub_end) + "</td><td><button class='btn btn-outline btn-sm' data-toggle='" + t.id + "'>" +
          (t.is_active ? "Suspend" : "Activate") + "</button></td></tr>";
      }).join("") || "<tr><td class='empty' colspan='6'>No tenants.</td></tr>";
    });
  }

  function loadPayments() {
    api("payments/").then(function (d) {
      pRows.innerHTML = d.items.map(function (p) {
        var btns = p.status === "pending"
          ? "<button class='btn btn-primary btn-sm' data-approve='" + p.id + "'>Approve</button> " +
            "<button class='btn btn-danger btn-sm' data-reject='" + p.id + "'>Reject</button>"
          : "";
        return "<tr><td>" + App.esc(p.tenant) + "</td><td>" + App.fmtPKR(p.amount_pkr) + "</td><td>" +
          App.esc(p.method) + "</td><td>" + App.esc(p.reference) + "</td><td>" + App.esc(p.status) +
          "</td><td>" + btns + "</td></tr>";
      }).join("") || "<tr><td class='empty' colspan='6'>No payments.</td></tr>";
    });
  }

  function loadPlans() {
    api("plans/").then(function (d) {
      planRows.innerHTML = d.items.map(function (p) {
        return "<tr><td>" + App.esc(p.name) + "</td><td>" + App.esc(p.price_pkr) + "</td><td>" +
          p.duration_days + "</td><td>" + (p.is_active ? "Yes" : "No") + "</td></tr>";
      }).join("");
    });
  }

  tRows.addEventListener("click", function (e) {
    var id = e.target.getAttribute("data-toggle");
    if (id) api("tenants/" + id + "/toggle/", "POST", {}).then(loadTenants);
  });
  pRows.addEventListener("click", function (e) {
    var a = e.target.getAttribute("data-approve"), r = e.target.getAttribute("data-reject");
    if (a) api("payments/" + a + "/approve/", "POST", {}).then(function () { loadPayments(); loadTenants(); });
    if (r) api("payments/" + r + "/reject/", "POST", {}).then(loadPayments);
  });
  tSearch.addEventListener("input", loadTenants);

  loadTenants(); loadPayments(); loadPlans();
})();