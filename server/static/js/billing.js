// Billing: shows subscription status and submits a payment (JSON via fetch).
(function () {
  var info = document.getElementById("subInfo");
  var form = document.getElementById("payForm");
  var st = document.getElementById("payStatus");

  App.api("me/").then(function (d) {
    info.textContent = d.ok ? "Logged in as " + d.name + " — " + d.tenant : "Could not load account.";
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    App.toast(st, "Submitting...", true);
    App.api("payments/submit/", "POST", {
      method: form.method.value,
      reference: form.reference.value.trim()
    }).then(function (d) {
      App.toast(st, d.ok ? d.message : d.error, d.ok);
    });
  });
})();