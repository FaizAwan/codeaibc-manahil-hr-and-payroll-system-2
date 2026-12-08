// Departments page (add, edit, delete, search) via AJAX.
(function () {
  var mgrSel = document.getElementById("mgrSelect");
  function loadManagers(done) {
    App.api("auth/me/").then(function () {}); // session check
    fetch("/api/employees/", { credentials: "same-origin" }).then(function () {});
    if (done) done();
  }

  CRUD({
    title: "department",
    list: "departments/",
    create: "departments/create/",
    update: function (id) { return "departments/" + id + "/update/"; },
    destroy: function (id) { return "departments/" + id + "/delete/"; },
    cols: 4,
    row: function (d) {
      return "<tr><td>" + App.esc(d.name) + "</td><td>" + App.esc(d.manager || "-") + "</td><td>" +
        d.employees + "</td><td class='actions'>" +
        "<button class='btn btn-outline btn-sm' data-act='edit' data-id='" + d.id + "'>Edit</button> " +
        "<button class='btn btn-danger btn-sm' data-act='delete' data-id='" + d.id + "'>Delete</button>" +
        "</td></tr>";
    },
    fill: function (form, item) {
      mgrSel.innerHTML = "<option value=''>-- none --</option>";
      if (item) { form.name.value = item.name; mgrSel.value = item.manager_id || ""; }
    }
  });
})();