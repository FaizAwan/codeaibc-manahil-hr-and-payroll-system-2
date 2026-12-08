// Shared front-site behaviour: mobile menu toggle
(function () {
  var toggle = document.getElementById("menuToggle");
  if (!toggle) return;
  toggle.addEventListener("click", function () {
    var links = document.getElementById("navLinks");
    links.classList.toggle("open");
    var actions = document.querySelector(".nav-actions");
    if (actions) actions.classList.toggle("open");
  });
})();