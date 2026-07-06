document.addEventListener("DOMContentLoaded", function () {
  // Auto-dismiss flash messages after 5s
  document.querySelectorAll(".flash-stack .alert").forEach(function (el) {
    setTimeout(function () {
      el.style.transition = "opacity .3s ease";
      el.style.opacity = "0";
      setTimeout(function () { el.remove(); }, 300);
    }, 5000);
  });

  // Enable the "Cast vote" button only once a candidate is selected
  const ballotForm = document.querySelector("[data-ballot-form]");
  if (ballotForm) {
    const submitBtn = ballotForm.querySelector("[data-submit-vote]");
    const radios = ballotForm.querySelectorAll('input[type="radio"]');
    radios.forEach(function (r) {
      r.addEventListener("change", function () {
        submitBtn.disabled = false;
        submitBtn.textContent = "Cast my vote";
      });
    });

    ballotForm.addEventListener("submit", function (e) {
      const checked = ballotForm.querySelector('input[type="radio"]:checked');
      if (!checked) {
        e.preventDefault();
        return;
      }
      const name = checked.closest(".candidate-option").querySelector(".c-name").textContent;
      if (!confirm("Confirm your vote for " + name + "? This cannot be changed afterwards.")) {
        e.preventDefault();
      } else {
        submitBtn.disabled = true;
        submitBtn.textContent = "Recording your vote…";
      }
    });
  }

  // Live countdown chips for election timing
  document.querySelectorAll("[data-countdown]").forEach(function (el) {
    const target = new Date(el.getAttribute("data-countdown")).getTime();
    function tick() {
      const diff = target - Date.now();
      if (diff <= 0) {
        el.textContent = el.getAttribute("data-expired-label") || "Ended";
        return;
      }
      const d = Math.floor(diff / 86400000);
      const h = Math.floor((diff % 86400000) / 3600000);
      const m = Math.floor((diff % 3600000) / 60000);
      el.textContent = d > 0 ? `${d}d ${h}h left` : h > 0 ? `${h}h ${m}m left` : `${m}m left`;
    }
    tick();
    setInterval(tick, 30000);
  });

  // Animate result bars in from 0 width on load
  document.querySelectorAll(".bar-fill[data-pct]").forEach(function (bar) {
    const pct = bar.getAttribute("data-pct");
    bar.style.width = "0%";
    requestAnimationFrame(function () {
      setTimeout(function () { bar.style.width = pct + "%"; }, 60);
    });
  });
});
