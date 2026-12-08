// Salary slips: net pay = days_worked * daily_rate - deductions (also previewed live).
(function () {
  var empSel = document.getElementById("empSelect");
  var monthBox = document.getElementById("monthBox");
  var form = document.getElementById("form");
  var preview = document.getElementById("netPreview");
  monthBox.value = new Date().toISOString().slice(0, 7);

  function updatePreview() {
    var days = parseFloat(form.days_worked.value) || 0;
    var rate = parseFloat(form.daily_rate.value) || 0;
    var ded = parseFloat(form.deductions.value) || 0;
    preview.value = App.fmtPKR(days * rate - ded);
  }
  ["days_worked", "daily_rate", "deductions"].forEach(function (n) {
    form[n].addEventListener("input", updatePreview);
  });

  CRUD({
    title: "salary slip",
    list: "salaries/",
    create: "salaries/create/",
    update: function (id) { return "salaries/" + id + "/update/"; },
    destroy: function (id) { return "salaries/" + id + "/delete/"; },
    cols: 7,
    extraQuery: function () { return "&month=" + encodeURIComponent(monthBox.value); },
    row: function (s) {
      var actions = (document.body.getAttribute("data-role") === "hr")
        ? "<button class='btn btn-outline btn-sm' data-act='edit' data-id='" + s.id + "'>Edit</button> " +
          "<button class='btn btn-danger btn-sm' data-act='delete' data-id='" + s.id + "'>Delete</button>"
        : "";
      return "<tr><td>" + App.esc(s.employee) + "</td><td>" + App.esc(s.month) + "</td><td>" +
        App.esc(s.days_worked) + "</td><td>" + App.fmtPKR(s.daily_rate) + "</td><td>" +
        App.fmtPKR(s.deductions) + "</td><td><strong>" + App.fmtPKR(s.net_pay) + "</strong></td>" +
        "<td class='actions'>" + actions + "</td></tr>";
    },
    fill: function (form2, item) {
      App.api("employees/").then(function (d) {
        App.fillSelect(empSel, d.items.map(function (e) { return { id: e.id, label: e.full_name }; }), "-- choose --");
        if (item) {
          empSel.value = item.employee_id; form2.month.value = item.month;
          form2.days_worked.value = item.days_worked; form2.daily_rate.value = item.daily_rate;
          form2.deductions.value = item.deductions;
        }
        updatePreview();
      });
    },
    onReady: function (load) {
      monthBox.addEventListener("change", load);
      load();
    }
  });
})();