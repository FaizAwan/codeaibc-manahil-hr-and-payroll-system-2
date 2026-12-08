// Sign up and login forms: they call the Django API with fetch (JSON).
(function () {
  function postJSON(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    }).then(function (r) { return r.json(); });
  }

  var signup = document.getElementById("signupForm");
  if (signup) {
    signup.addEventListener("submit", function (e) {
      e.preventDefault();
      var st = document.getElementById("signupStatus");
      st.className = "status";
      st.textContent = "Creating workspace...";
      postJSON("api/auth/signup/", {
        business_name: signup.business_name.value.trim(),
        full_name: signup.full_name.value.trim(),
        email: signup.email.value.trim(),
        password: signup.password.value
      }).then(function (res) {
        if (res.ok) { window.location.href = res.redirect || "app/dashboard/"; }
        else { st.className = "status err"; st.textContent = res.error; }
      }).catch(function () {
        st.className = "status err";
        st.textContent = "Backend not running. See How to run.";
      });
    });
  }

  var login = document.getElementById("loginForm");
  if (login) {
    login.addEventListener("submit", function (e) {
      e.preventDefault();
      var st = document.getElementById("loginStatus");
      st.className = "status";
      st.textContent = "Logging in...";
      postJSON("api/auth/login/", {
        username: login.username.value.trim(),
        password: login.password.value
      }).then(function (res) {
        if (res.ok) { window.location.href = res.redirect || "app/dashboard/"; }
        else { st.className = "status err"; st.textContent = res.error; }
      }).catch(function () {
        st.className = "status err";
        st.textContent = "Backend not running. See How to run.";
      });
    });
  }
})();