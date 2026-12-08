// Loads dashboard totals with fetch (JSON) and renders the stat cards.
(function () {
  var grid = document.getElementById("statGrid");
  var labels = [
    ["employees", "Total employees"], ["active_employees", "Active employees"],
    ["departments", "Departments"], ["present_today", "Present today"],
    ["absent_today", "Absent today"], ["pending_leaves", "Pending leaves"],
    ["payroll_this_month", "Payroll this month (PKR)"], ["payroll_slips", "Salary slips this month"]
  ];
  function load() {
    App.api("dashboard/").then(function (d) {
      if (!d.ok) { grid.innerHTML = "<p class='muted'>" + App.esc(d.error) + "</p>"; return; }
      grid.innerHTML = labels.map(function (l) {
        var v = d[l[0]];
        if (l[0] === "payroll_this_month") v = App.fmtPKR(v);
        return "<div class='stat-box'><span>" + l[1] + "</span><strong>" + App.esc(v) + "</strong></div>";
      }).join("");
    });
  }
  load();
})();