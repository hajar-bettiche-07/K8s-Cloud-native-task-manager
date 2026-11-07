document.addEventListener("DOMContentLoaded", () => {
  // Confirmation avant suppression
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm(form.dataset.confirm)) {
        event.preventDefault();
      }
    });
  });

  // Messages flash : bouton de fermeture + disparition auto des succès
  document.querySelectorAll(".flash").forEach((flash) => {
    const close = () => flash.remove();
    const btn = flash.querySelector(".flash-close");
    if (btn) btn.addEventListener("click", close);
    if (flash.classList.contains("flash-success")) setTimeout(close, 5000);
  });

  // Évite le double envoi des formulaires d'ajout/modification
  document.querySelectorAll("form.task-form").forEach((form) => {
    form.addEventListener("submit", () => {
      const button = form.querySelector("button[type='submit']");
      if (button) setTimeout(() => { button.disabled = true; }, 0);
    });
  });
});