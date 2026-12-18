(function () {
  "use strict";

  var form = document.getElementById("join");
  var done = document.getElementById("join-done");
  var failed = document.getElementById("join-failed");
  var api = ((window.NANDA_JOIN || {}).apiUrl || "").replace(/\/+$/, "");
  if (!form || !done) {
    return;
  }

  function showError(field, show) {
    var input = form.elements[field];
    form.querySelector('[data-error-for="' + field + '"]').hidden = !show;
    input.setAttribute("aria-invalid", String(show));
    return show;
  }

  function validate(values) {
    var badName = showError("name", !values.name);
    var badEmail = showError("email", !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(values.email));
    if (badName || badEmail) {
      form.elements[badName ? "name" : "email"].focus();
    }
    return !(badName || badEmail);
  }

  function finish(values) {
    document.getElementById("join-done-name").textContent = ", " + values.name.split(/\s+/)[0];
    document.getElementById("join-done-email").textContent = values.email;
    form.hidden = true;
    done.hidden = false;
    done.focus();
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var values = {
      name: form.elements.name.value.trim(),
      email: form.elements.email.value.trim(),
      website: form.elements.website.value,
    };
    failed.hidden = true;
    if (!validate(values)) {
      return;
    }
    var button = form.querySelector("button[type=submit]");
    button.disabled = true;
    fetch(api + "/api/join", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(values),
    })
      .then(function (response) {
        if (response.status === 422) {
          showError("email", true);
          form.elements.email.focus();
          return;
        }
        if (!response.ok) {
          throw new Error("join failed: " + response.status);
        }
        finish(values);
      })
      .catch(function () {
        failed.hidden = false;
      })
      .then(function () {
        button.disabled = false;
      });
  });
})();
