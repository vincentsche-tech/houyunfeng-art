/* Hou Yunfeng — site behaviour. No dependencies. */
(function () {
  "use strict";

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---- nav ------------------------------------------------------------- */
  var nav = document.getElementById("nav");
  var toggle = document.getElementById("navToggle");

  function onScroll() {
    if (!nav) return;
    nav.classList.toggle("is-scrolled", window.scrollY > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.textContent = open ? "Close" : "Menu";
    });
  }

  /* ---- reveal on scroll ------------------------------------------------ */
  var revealables = document.querySelectorAll(".reveal");
  if (!reduce && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add("is-in");
          io.unobserve(e.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.05 });
    revealables.forEach(function (el) { io.observe(el); });
  } else {
    revealables.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* ---- fade images in once decoded ------------------------------------- */
  document.querySelectorAll("img").forEach(function (img) {
    if (img.complete) {
      img.classList.add("is-loaded");
    } else {
      img.addEventListener("load", function () { img.classList.add("is-loaded"); });
    }
  });

  /* ---- lightbox -------------------------------------------------------- */
  var gallery = document.querySelector(".work-hero");
  if (gallery) {
    var lb = document.createElement("div");
    lb.className = "lb";
    lb.setAttribute("role", "dialog");
    lb.setAttribute("aria-label", "Enlarged image");
    lb.innerHTML = '<button class="lb__close" type="button">Close</button><img alt="">';
    document.body.appendChild(lb);

    var lbImg = lb.querySelector("img");
    var closeBtn = lb.querySelector(".lb__close");

    function open(src, alt) {
      lbImg.src = src;
      lbImg.alt = alt || "";
      lb.classList.add("is-open");
      document.body.classList.add("is-locked");
      closeBtn.focus();
    }
    function close() {
      lb.classList.remove("is-open");
      document.body.classList.remove("is-locked");
      lbImg.removeAttribute("src");
    }

    gallery.querySelectorAll("img:not(.lb img)").forEach(function (img) {
      img.addEventListener("click", function () {
        var large = img.currentSrc || img.src;
        open(large, img.alt);
      });
    });
    lb.addEventListener("click", function (e) {
      if (e.target === lb || e.target === closeBtn) close();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") close();
    });
  }

  /* ---- enquiry form ---------------------------------------------------- */
  var form = document.getElementById("inquiryForm");
  if (!form) return;

  var status = document.getElementById("formStatus");
  var btn = document.getElementById("submitBtn");

  // Pre-fill the subject when arriving from a work page (?work=slug).
  var params = new URLSearchParams(window.location.search);
  var work = params.get("work");
  if (work) {
    var sel = form.querySelector("#subject");
    Array.prototype.forEach.call(sel.options, function (o) {
      if (o.value.toLowerCase().indexOf(work.replace(/-/g, " ")) !== -1) sel.value = o.value;
    });
    var map = {
      "whispers-of-light": "Whispers of Light",
      "whispers-of-light-no-2": "Whispers of Light No. 2",
      "whispers-of-light-no-3": "Whispers of Light No. 3",
      "gathering-azure": "Gathering Azure",
      "rose-drift": "Rose Drift",
      "soft-rose-light": "Soft Rose Light",
      "drifting-gleam": "Drifting Gleam"
    };
    if (map[work] && sel) {
      Array.prototype.forEach.call(sel.options, function (o) {
        if (o.value.indexOf(map[work]) === 0) sel.value = o.value;
      });
    }
  }

  function say(msg, state) {
    status.textContent = msg;
    if (state) status.setAttribute("data-state", state);
    else status.removeAttribute("data-state");
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var data = Object.fromEntries(new FormData(form).entries());
    if (!data.name || !data.email || !data.message) {
      say("Name, email and message are needed.", "err");
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email)) {
      say("That email address looks incomplete.", "err");
      return;
    }

    btn.disabled = true;
    say("Sending…");

    fetch("/api/inquire/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    })
      .then(function (r) {
        return r.json().then(function (j) { return { ok: r.ok, body: j }; });
      })
      .then(function (res) {
        if (res.ok && res.body && res.body.sent) {
          form.reset();
          say("Thank you — your enquiry has been received. A reply follows within two working days.", "ok");
        } else {
          throw new Error((res.body && res.body.error) || "send failed");
        }
      })
      .catch(function () {
        var mail = "mailto:studio@houyunfeng.art?subject=" +
          encodeURIComponent("Enquiry: " + (data.subject || "works")) +
          "&body=" + encodeURIComponent(
            (data.name || "") + "\n" + (data.country || "") + "\n\n" + (data.message || "")
          );
        status.innerHTML = 'The form could not reach the server. ' +
          '<a href="' + mail + '" style="border-bottom:1px solid currentColor">Send it as an email instead</a>.';
        status.setAttribute("data-state", "err");
      })
      .finally(function () {
        btn.disabled = false;
      });
  });
})();
