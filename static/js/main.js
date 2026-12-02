/* EcoTrack – small, dependency-free front-end helpers. */
(function () {
  "use strict";

  /* --- Mobile navigation ------------------------------------------------ */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });

    nav.addEventListener("click", function (event) {
      if (event.target.tagName === "A") {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && nav.classList.contains("is-open")) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });

    document.addEventListener("click", function (event) {
      if (!nav.contains(event.target) && !toggle.contains(event.target)) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* --- Flash messages --------------------------------------------------- */
  document.querySelectorAll(".flash").forEach(function (flash) {
    var close = flash.querySelector(".flash-close");

    function hide() {
      flash.classList.add("is-hiding");
      window.setTimeout(function () {
        flash.remove();
      }, 250);
    }

    if (close) close.addEventListener("click", hide);
    window.setTimeout(hide, 8000);
  });

  /* --- Current year ----------------------------------------------------- */
  document.querySelectorAll("[data-year]").forEach(function (node) {
    node.textContent = String(new Date().getFullYear());
  });

  /* --- Auto-submit filter selects -------------------------------------- */
  document.querySelectorAll("select[data-autosubmit]").forEach(function (select) {
    select.addEventListener("change", function () {
      if (select.form) select.form.submit();
    });
  });

  /* --- Form validation -------------------------------------------------- */
  function messageFor(field) {
    var validity = field.validity;

    if (validity.valid) return "";

    if (validity.valueMissing) {
      if (field.tagName === "SELECT") return "Please choose an option.";
      return "This field is required.";
    }
    if (validity.typeMismatch && field.type === "email") {
      return "Enter a valid email, for example name@example.com.";
    }
    if (validity.badInput) return "Enter a number.";
    if (validity.rangeUnderflow) return "Enter a value of at least " + field.min + ".";
    if (validity.rangeOverflow) return "Enter a value of " + field.max + " or less.";
    if (validity.stepMismatch) return "Enter a whole number.";
    if (validity.tooShort) return "Use at least " + field.minLength + " characters.";
    if (validity.tooLong) return "Use " + field.maxLength + " characters or fewer.";
    return "Please check this value.";
  }

  function setError(field, message) {
    var slot = field.form && field.form.querySelector('[data-error-for="' + field.name + '"]');
    if (!slot) {
      slot = document.querySelector('[data-error-for="' + field.name + '"]');
    }
    if (slot) slot.textContent = message;

    if (field.type !== "hidden") {
      field.classList.toggle("is-invalid", Boolean(message));
      if (message) {
        field.setAttribute("aria-invalid", "true");
      } else {
        field.removeAttribute("aria-invalid");
      }
    }
  }

  document.querySelectorAll("form[data-validate]").forEach(function (form) {
    var fields = Array.prototype.slice
      .call(form.querySelectorAll("input, select, textarea"))
      .filter(function (field) {
        return field.type !== "hidden" && !field.disabled;
      });

    fields.forEach(function (field) {
      field.addEventListener("blur", function () {
        if (field.value !== "" || field.required) {
          setError(field, messageFor(field));
        }
      });

      field.addEventListener("input", function () {
        if (field.classList.contains("is-invalid")) {
          setError(field, messageFor(field));
        }
      });

      field.addEventListener("change", function () {
        if (field.tagName === "SELECT" || field.type === "date") {
          setError(field, messageFor(field));
        }
      });
    });

    form.addEventListener("submit", function (event) {
      var firstInvalid = null;

      fields.forEach(function (field) {
        var message = messageFor(field);
        if (message && field.type === "date" && field.min && field.value && field.value < field.min) {
          message = "Choose today or a later date.";
        }
        setError(field, message);
        if (message && !firstInvalid) firstInvalid = field;
      });

      if (firstInvalid) {
        event.preventDefault();
        firstInvalid.focus();
        firstInvalid.scrollIntoView({ block: "center", behavior: "smooth" });
      }
    });
  });
})();
