// Leave requests page: apply, edit, delete, search, and approve/reject (HR and manager).
(function () {
  var role = document.body.getAttribute("data-role");
  var rowsEl = document.getElementById("rows");

  var base = CRUD({
    title: "leave request",
    list: "leaves/",
    create: "leaves/create/",
    update: function (id) { return "leaves/" + id + "/update/"; },
    destroy: function (id) { return "leaves/" + id + "/delete/"; },
    cols: 7,
    row: function (l) {
      var approve = (role === "hr" || role === "manager") && l.status === "pending"
        ? "<button class='btn btn-primary btn-sm' data-act='approve' data-id='" + l.id + "'>Approve</button> " +
          "<button class='btn btn-danger btn-sm' data-act='reject' data-id='" + l.id + "'>Reject</button> "
        : "";
      return "<tr><td>" + App.esc(l.employee) + "</td><td>" + App.esc(l.start_date) + "</td><td>" +
        App.esc(l.end_date) + "</td><td>" + l.days + "</td><td>" + App.esc(l.reason) + "</td><td>" +
        App.esc(l.status_label) + "</td><td class='actions'>" + approve +
        "<button class='btn btn-outline btn-sm' data-act='edit' data-id='" + l.id + "'>Edit</button> " +
        "<button class='btn btn-danger btn-sm' data-act='delete' data-id='" + l.id + "'>Delete</button>" +
        "</td></tr>";
    },
    fill: function (form, item) {
      if (item) { form.start_date.value = item.start_date; form.end_date.value = item.end_date; form.reason.value = item.reason; }
    }
  });

  // Approve / reject a pending request
  rowsEl.addEventListener("click", function (e) {
    var btn = e.target.closest("button[data-act=approve], button[data-act=reject]");
    if (!btn) return;
    var status = btn.getAttribute("data-act") === "approve" ? "approved" : "rejected";
    App.api("leaves/" + btn.getAttribute("data-id") + "/update/", "POST", { status: status })
      .then(function (d) { if (d.ok) base.reload(); else alert(d.error); });
  });
})();