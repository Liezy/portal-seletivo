for (const link of document.querySelectorAll("[data-confirmacao]")) {
    const dialogo = document.getElementById(link.dataset.confirmacao);
    if (typeof dialogo?.showModal !== "function") continue;

    link.setAttribute("aria-haspopup", "dialog");
    link.addEventListener("click", (evento) => {
        if (evento.button !== 0 || evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) return;
        evento.preventDefault();
        dialogo.hidden = false;
        dialogo.showModal();
    });
    dialogo.addEventListener("close", () => {
        link.focus();
    });
}

for (const disclosure of document.querySelectorAll("[data-disclosure]")) {
    disclosure.addEventListener("focusout", (evento) => {
        if (evento.relatedTarget && !disclosure.contains(evento.relatedTarget)) disclosure.open = false;
    });
    disclosure.addEventListener("keydown", (evento) => {
        if (evento.key !== "Escape" || !disclosure.open) return;
        evento.stopPropagation();
        disclosure.open = false;
        disclosure.querySelector("summary").focus();
    });
    disclosure.addEventListener("toggle", () => {
        if (!disclosure.open) return;
        for (const outro of document.querySelectorAll("[data-disclosure][open]")) {
            if (outro !== disclosure) outro.open = false;
        }
    });
}

document.addEventListener("click", (evento) => {
    for (const disclosure of document.querySelectorAll("[data-disclosure][open]")) {
        if (!disclosure.contains(evento.target)) disclosure.open = false;
    }
});

const movimentoReduzido = window.matchMedia("(prefers-reduced-motion: reduce)");
const toasts = document.querySelectorAll("[data-toast]");
if (toasts.length) {
    const pilha = document.createElement("div");
    pilha.className = "toast toast-end toast-bottom z-40 w-full max-w-sm";
    document.body.append(pilha);
    for (const toast of toasts) {
        const origem = toast.parentElement;
        pilha.append(toast);
        toast.dataset.toastAtivo = "";
        if (!origem.children.length) origem.remove();
        const botao = toast.querySelector("[data-dispensar-toast]");
        botao.hidden = false;
        botao.addEventListener("click", async () => {
            if (!movimentoReduzido.matches && typeof toast.animate === "function") {
                const saida = toast.animate([
                    { opacity: getComputedStyle(toast).opacity, transform: getComputedStyle(toast).transform },
                    { opacity: 0, transform: "translateY(4px)" },
                ], { duration: 130, easing: "ease-out", fill: "forwards" });
                await saida.finished.catch(() => {});
            }
            toast.remove();
            const proximo = pilha.querySelector("[data-dispensar-toast]");
            if (proximo) {
                proximo.focus();
            } else {
                pilha.remove();
                document.getElementById("conteudo")?.focus();
            }
        }, { once: true });
    }
}

const envios = new Map();
document.addEventListener("submit", (evento) => {
    const form = evento.target;
    if (!form.matches("[data-envio]") || evento.defaultPrevented) return;
    if (envios.has(form)) {
        evento.preventDefault();
        return;
    }

    const botao = evento.submitter || form.querySelector("[data-texto-envio]");
    if (!botao?.dataset.textoEnvio) return;
    const status = document.getElementById(form.dataset.statusEnvio);
    envios.set(form, { botao, status, rotulo: botao.textContent });
    form.setAttribute("aria-busy", "true");
    botao.setAttribute("aria-disabled", "true");
    botao.textContent = botao.dataset.textoEnvio;
    if (status) status.textContent = botao.dataset.textoEnvio;
});

window.addEventListener("pageshow", () => {
    for (const [form, { botao, status, rotulo }] of envios) {
        form.removeAttribute("aria-busy");
        botao.removeAttribute("aria-disabled");
        botao.textContent = rotulo;
        if (status) status.textContent = "";
    }
    envios.clear();
});
