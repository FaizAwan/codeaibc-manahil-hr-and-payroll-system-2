// Sends the contact form as JSON to the Django API and saves it in the database.
// When the static preview is open (no backend), it shows a friendly message instead.
(function () {
  var form = document.getElementById("contactForm");
  if (!form) return;
  var status = document.getElementById("contactStatus");

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var data = {
      name: form.name.value.trim(),
      email: form.email.value.trim(),
      phone: form.phone.value.trim(),
      message: form.message.value.trim()
    };
    if (!data.name || !data.email || !data.message) {
      status.className = "status err";
      status.textContent = "Please fill in name, email and message.";
      return;
    }
    status.className = "status";
    status.textContent = "Sending...";

    fetch("api/contact/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    })
      .then(function (r) { return r.json(); })
      .then(function (res) {
        if (res.ok) {
          status.className = "status ok";
          status.textContent = "Thank you! Your message has been saved.";
          form.reset();
        } else {
          status.className = "status err";
          status.textContent = res.error || "Could not send message.";
        }
      })
      .catch(function () {
        status.className = "status err";
        status.textContent = "Backend not running. Start the Django server (see How to run).";
      });
  });
})();