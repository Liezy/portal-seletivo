for (const grupo of document.querySelectorAll("[data-campo-senha]")) {
    const campo = grupo.querySelector('input[type="password"]');
    const botao = grupo.querySelector("button");

    function atualizar(visivel) {
        campo.type = visivel ? "text" : "password";
        botao.textContent = visivel ? "Ocultar" : "Mostrar";
        botao.setAttribute("aria-label", `${botao.textContent} ${botao.dataset.rotuloSenha}`);
    }

    atualizar(false);
    botao.hidden = false;
    grupo.dataset.senhaInterativa = "";
    botao.addEventListener("click", () => atualizar(campo.type === "password"));
    window.addEventListener("pageshow", () => atualizar(false));
}

const erro = document.querySelector("[data-erro-acesso], .auth-form [aria-invalid='true']");
erro?.focus();
