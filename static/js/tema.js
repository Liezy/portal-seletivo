(() => {
    const root = document.documentElement;
    const storageKey = "portal-tema";
    const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
    let preference;
    try {
        preference = localStorage.getItem(storageKey);
    } catch {
        // The toggle also works when storage is unavailable.
    }

    function update() {
        const dark = preference === "escuro" || (!preference && systemTheme.matches);
        root.dataset.theme = dark ? "institucional-escuro" : "institucional";
        document.querySelectorAll("[data-tema]").forEach(button => {
            button.setAttribute("aria-pressed", String(dark));
            button.title = dark ? "Ativar modo claro" : "Ativar modo escuro";
        });
    }

    update();
    systemTheme.addEventListener("change", update);
    document.addEventListener("DOMContentLoaded", () => {
        update();
        document.querySelectorAll("[data-tema]").forEach(button => {
            button.hidden = false;
            button.addEventListener("click", () => {
                preference = root.dataset.theme === "institucional-escuro" ? "claro" : "escuro";
                try {
                    localStorage.setItem(storageKey, preference);
                } catch {
                    // Keep the current page's preference.
                }
                update();
            });
        });
    });
})();
