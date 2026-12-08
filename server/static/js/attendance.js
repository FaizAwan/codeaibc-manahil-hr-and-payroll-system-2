// Attendance page: mark, edit, delete and search via AJAX.
(function () {
  var empSel = document.getElementById("empSelect");
  var monthBox = document.getElementById("monthBox");
  monthBox.value = new Date().toISOString().slice(0, 7);

  CRUD({
    title: "attendance",
    list: "attendance/",
    create: "attendance/create/",
    update: function (id) { return "attendance/" + id + "/update/"; },
    destroy: function (id) { return "attendance/" + id + "/delete/"; },
    cols: 4,
    extraQuery: function () { return "&month=" + encodeURIComponent(monthBox.value); },
    row: function (a) {
      return "<tr><td>" + App.esc(a.date) + "</td><td>" + App.esc(a.employee) + "</td><td>" +
        App.esc(a.status_label) + "</td><td class='actions'>" +
        "<button class='btn btn-outline btn-sm' data-act='edit' data-id='" + a.id + "'>Edit</button> " +
        "<button class='btn btn-danger btn-sm' data-act='delete' data-id='" + a.id + "'>Delete</button>" +
        "</td></tr>";
    },
    fill: function (form, item) {
      App.api("employees/").then(function (d) {
        App.fillSelect(empSel, d.items.map(function (e) { return { id: e.id, label: e.full_name }; }), "-- choose --");
        if (item) { empSel.value = item.employee_id; form.date.value = item.date; form.status.value = item.status; }
      });
    },
    onReady: function (load) {
      monthBox.addEventListener("change", load);
      load();
    }
  });
})();