document.querySelectorAll("[data-tabs]").forEach((container) => {
  container.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      container.querySelectorAll(".tab").forEach((other) => other.classList.toggle("active", other === tab));
      container.querySelectorAll("[data-panel]").forEach((panel) => {
        panel.hidden = panel.dataset.panel !== tab.dataset.tab;
      });
    });
  });
});

function flashCopied(button) {
  button.textContent = "Copied";
  setTimeout(() => (button.textContent = "Copy"), 1500);
}

document.querySelectorAll("[data-copy]").forEach((button) => {
  button.addEventListener("click", () => {
    const visible = button.closest(".code-window").querySelector("[data-panel]:not([hidden]) code");
    navigator.clipboard.writeText(visible.textContent);
    flashCopied(button);
  });
});

document.querySelectorAll("[data-copy-key]").forEach((button) => {
  button.addEventListener("click", () => {
    navigator.clipboard.writeText(button.dataset.copyKey);
    flashCopied(button);
  });
});
