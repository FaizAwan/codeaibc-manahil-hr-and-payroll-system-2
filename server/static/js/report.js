// Monthly payroll report: loads rows through AJAX and prints via the browser.
(function () {
  var monthBox = document.getElementById("monthBox");
  var rows = document.getElementById("rows");
  var totalEl = document.getElementById("total");
  monthBox.value = new Date().toISOString().slice(0, 7);

  function load() {
    App.api("report/?month=" + encodeURIComponent(monthBox.value)).then(function (d) {
      if (!d.ok) { rows.innerHTML = "<tr><td class='empty' colspan='7'>" + App.esc(d.error) + "</td></tr>"; return; }
      if (!d.rows.length) { rows.innerHTML = "<tr><td class='empty' colspan='7'>No salary slips for this month.</td></tr>"; }
      else {
        rows.innerHTML = d.rows.map(function (r) {
          return "<tr><td>" + App.esc(r.employee) + "</td><td>" + App.esc(r.department) + "</td><td>" +
            App.esc(r.month) + "</td><td>" + App.esc(r.days_worked) + "</td><td>" + App.fmtPKR(r.daily_rate) +
            "</td><td>" + App.fmtPKR(r.deductions) + "</td><td>" + App.fmtPKR(r.net_pay) + "</td></tr>";
        }).join("");
      }
      totalEl.textContent = App.fmtPKR(d.total);
    });
  }
  document.getElementById("loadBtn").addEventListener("click", load);
  load();
})();