// Generic AJAX list/search/add/edit/delete helper used by every CRUD page.
// Each page passes its own config: endpoints, columns to draw and form handling.
window.CRUD = function (cfg) {
  var rows = document.getElementById("rows");
  var search = document.getElementById("searchBox");
  var modal = document.getElementById("modal");
  var form = document.getElementById("form");
  var statusEl = document.getElementById("formStatus");
  var editingId = null;
  var timer = null;
  var items = [];

  function load() {
    var q = search ? search.value.trim() : "";
    var extra = cfg.extraQuery ? cfg.extraQuery() : "";
    App.api(cfg.list + "?q=" + encodeURIComponent(q) + extra).then(function (d) {
      if (!d.ok) { rows.innerHTML = "<tr><td class='empty'>" + App.esc(d.error) + "</td></tr>"; return; }
      items = d.items;
      if (!items.length) { rows.innerHTML = "<tr><td class='empty' colspan='" + cfg.cols + "'>No records found.</td></tr>"; return; }
      rows.innerHTML = items.map(cfg.row).join("");
    });
  }

  function openModal(item) {
    editingId = item ? item.id : null;
    form.reset();
    statusEl.textContent = "";
    document.getElementById("modalTitle").textContent = (item ? "Edit " : "Add ") + cfg.title;
    if (cfg.fill) cfg.fill(form, item);
    modal.hidden = false;
  }
  function closeModal() { modal.hidden = true; }

  function collect() {
    var data = {};
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.name) return;
      data[el.name] = el.type === "checkbox" ? el.checked : el.value;
    });
    return data;
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var url = editingId ? cfg.update(editingId) : cfg.create;
    App.toast(statusEl, "Saving...", true);
    App.api(url, "POST", collect()).then(function (d) {
      if (d.ok) { closeModal(); load(); }
      else App.toast(statusEl, d.error || "Could not save.", false);
    });
  });

  rows.addEventListener("click", function (e) {
    var btn = e.target.closest("button[data-act]");
    if (!btn) return;
    var id = btn.getAttribute("data-id");
    var item = items.filter(function (i) { return String(i.id) === id; })[0];
    if (btn.getAttribute("data-act") === "edit") openModal(item);
    if (btn.getAttribute("data-act") === "delete") {
      if (!confirm("Delete this record?")) return;
      App.api(cfg.destroy(id), "POST", {}).then(function (d) {
        if (d.ok) load(); else alert(d.error);
      });
    }
  });

  var addBtn = document.getElementById("addBtn");
  if (addBtn) addBtn.addEventListener("click", function () { openModal(null); });
  document.getElementById("cancelBtn").addEventListener("click", closeModal);
  if (search) search.addEventListener("input", function () {
    clearTimeout(timer); timer = setTimeout(load, 300);
  });
  if (cfg.onReady) cfg.onReady(load);
  else load();

  return { reload: load, openModal: openModal, closeModal: closeModal };
};