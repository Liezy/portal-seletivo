# Design system do portal

O tema DaisyUI `institucional` é carregado pelas bases pública e administrativa. As telas compartilham a mesma hierarquia visual, com verde-escuro para ações principais, superfícies claras e cores de estado acompanhadas de texto.

## Fundamentos

| Padrão | Uso |
| --- | --- |
| Cores | `primary` (#12382b) para ações principais, `base-100` (#ffffff) para superfícies, `base-200` (#f6f8f5) para o fundo e `base-300` (#dbe4dd) para divisórias. Use `base-content` para texto e `neutral` para apoio. A escala `portal-*` continua disponível nos layouts existentes. |
| Tipografia | Segoe UI com fallback para a fonte do sistema. Use `text-3xl font-semibold` para título de página, `text-xl font-semibold` para seções, `text-base` para conteúdo e `text-sm` para rótulos e metadados. |
| Espaçamento e superfícies | Use múltiplos de 4 px, com `gap-2` entre ações, `gap-4` entre campos e `mt-6` entre seções. Use bordas de 1 px, raio de 6 px em controles e de 8 px em superfícies. Reserve `shadow-sm` para elementos sobrepostos. |
| Interação e ícones | Controles principais têm pelo menos 44 px de altura. Use foco visível, rótulos associados aos campos e texto em ações destrutivas. Use `portal-icon` para alinhar ícones de navegação em uma área de 20 px e `aria-hidden="true"` quando o texto já descreve a ação. |

## Componentes

| Componente | Padrão |
| --- | --- |
| Botões | `btn btn-primary min-h-11` para a ação principal, `btn btn-outline min-h-11` para alternativas, `btn btn-ghost min-h-11` para cancelar e `btn btn-error min-h-11` para confirmar exclusões. |
| Campos | Use `input`, `select`, `textarea` ou `file-input`. Coloque o rótulo acima do campo e a ajuda ou erro abaixo. Preserve o `aria-invalid` e o `aria-describedby` gerados pelo Django. |
| Badges | Use `badge badge-soft` com texto. O include `componentes/situacao_processo.html` recebe `processo` e associa aberto a sucesso, em andamento a aviso e encerrado a neutro. |
| Tabelas | Use `table` dentro de um contêiner `overflow-x-auto` com `tabindex="0"`, `role="region"` e nome acessível. Use cabeçalhos com `scope` e números alinhados com `tabular-nums` quando adequado. |
| Alertas e toasts | Inclua `componentes/mensagens.html` em páginas que recebem mensagens do Django. Erros ficam no fluxo da página. Sucessos aparecem como toasts que o usuário pode fechar. Sem JavaScript, a confirmação aparece no fluxo da página. Preserve a validação de campo junto ao controle. |
| Confirmação | Inclua `componentes/confirmacao.html` com `destino`, `dialogo_id` único, `rotulo`, `acao`, `titulo` e `descricao`. A confirmação usa `POST` com CSRF, com foco inicial em **Cancelar**. O link leva à página de confirmação existente quando o navegador não consegue abrir o diálogo. |
| Estados vazios | Use `portal-empty` no item ou parágrafo que informa o que está vazio. Uma próxima ação pode aparecer junto à mensagem quando já existir um destino relevante. |

## Movimento e envio de formulários

O portal usa transições curtas para ações e divulgações nativas com `details` e `summary`. O menu e o filtro mobile recebem `data-disclosure` para fechar com Escape ou clique fora. Modais e toasts mantêm o foco em um controle válido ao fechar. A preferência por movimento reduzido desativa essas animações.

Use `data-envio` no formulário e `data-texto-envio` no botão de texto para mostrar o andamento de um POST. O envio começa normalmente, e tentativas repetidas no mesmo formulário são bloqueadas enquanto a página aguarda a resposta.

Recompile com `npm.cmd run css:build` no PowerShell. Durante a edição, `npm.cmd run css:watch` recompila ao salvar.
