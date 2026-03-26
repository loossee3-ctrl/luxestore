(() => {
  const langSelect = document.getElementById("langSelect");
  if (langSelect) {
    langSelect.addEventListener("change", (e) => {
      const lang = e.target.value;
      window.location.href = `/set-lang/${encodeURIComponent(lang)}`;
    });
  }

  const themeToggle = document.getElementById("themeToggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      const isDark = document.body.classList.contains("theme-dark");
      window.location.href = isDark ? "/set-theme/light" : "/set-theme/dark";
    });
  }
})();

