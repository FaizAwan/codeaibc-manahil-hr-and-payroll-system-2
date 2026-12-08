// Employees page: uses the generic CRUD helper with AJAX calls.
(function () {
  var role = document.body.getAttribute("data-role");
  var deptSel = document.getElementById("deptSelect");

  function loadDepts(done) {
    App.api("departments/").then(function (d) {
      App.fillSelect(deptSel, d.items.map(function (x) { return { id: x.id, label: x.name }; }), "-- none --");
      if (done) done();
    });
  }

  CRUD({
    title: "employee",
    list: "employees/",
    create: "employees/create/",
    update: function (id) { return "employees/" + id + "/update/"; },
    destroy: function (id) { return "employees/" + id + "/delete/"; },
    cols: 7,
    row: function (e) {
      var actions = (role === "hr")
        ? "<button class='btn btn-outline btn-sm' data-act='edit' data-id='" + e.id + "'>Edit</button> " +
          "<button class='btn btn-danger btn-sm' data-act='delete' data-id='" + e.id + "'>Delete</button>"
        : "";
      return "<tr><td>" + App.esc(e.code) + "</td><td>" + App.esc(e.full_name) + "</td><td>" +
        App.esc(e.designation) + "</td><td>" + App.esc(e.department) + "</td><td>" +
        App.fmtPKR(e.daily_rate) + "</td><td>" + (e.is_active ? "Active" : "Inactive") +
        "</td><td class='actions'>" + actions + "</td></tr>";
    },
    fill: function (form, item) {
      loadDepts(function () {
        if (!item) return;
        form.code.value = item.code; form.full_name.value = item.full_name;
        form.email.value = item.email; form.phone.value = item.phone;
        form.designation.value = item.designation; deptSel.value = item.department_id || "";
        form.daily_rate.value = item.daily_rate; form.joined_on.value = item.joined_on;
        form.is_active.checked = item.is_active;
      });
    },
    onReady: function (load) { loadDepts(); load(); }
  });
})();