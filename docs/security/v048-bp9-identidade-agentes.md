---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bp9-identidade-agentes
commit: d673dd8a08dba27924d04b13b55a68f667dff8f2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.761, PR 1059, guia de identidade dos agentes)

Escopo lido: diff `c7616aea...d673dd8a` inteiro (3 arquivos, 54 linhas, só texto): `docs/identidade-agentes.md`, `templates/projeto/docs/engineering/identidade-agentes.md`, `changelog.d/v048-bp9-identidade-agentes.md`. Conferido contra `docs/propostas/bp9-identidade-agentes.md` e `docs/token-dos-agentes.md`.

Gatilhos: credenciais (token dos agentes), proteção de branch e rulesets (só texto, nenhuma mudança efetiva).

## Resultado
O guia é neutro (nenhum nome de projeto, pessoa ou stack; `R-NEUTRO`), não pede credencial ao agente nem a exibe, não afrouxa proteção: mantém sem administração, sem `workflow` por padrão, sem "sem expiração", ruleset e lista de exceção com o dono (`R-CONFORMIDADE`) e o custo de plano pago como decisão do dono (`R-CUSTO`). O que diz sobre token (escopos de A, B e C, validade de 1 hora do App, fine-grained fora de repositório de conta pessoal onde o robô é colaborador) e sobre proteção (Write e Maintain fora da Bypass list; privado em plano gratuito sem proteção) está certo. Quatro imprecisões de texto, nenhuma explorável: recomendações abaixo, a corrigir antes do merge.

## Achados
- A1 (recomendado) docs/identidade-agentes.md:36 · "fora do alcance do agente" vale para a chave do App, não para o token: o token fica no ambiente do processo do agente por construção. Dizer que a contenção do token é escopo, validade curta e leitura de arquivos negada, sem prometer que o agente não o alcança.
- A2 (recomendado) docs/identidade-agentes.md:44 · na opção C o passo 5 não confere: token de instalação de App não tem usuário (`gh api user` responde 403) e o repositório pode não trazer `.permissions`. Dar a conferência própria da C (ex.: `gh api installation/repositories` lista só este repositório).
- A3 (recomendado) docs/identidade-agentes.md:28 · "até 90 dias" na coluna Validade lê como limite do GitHub; no token classic é escolha da fábrica (o GitHub aceita data livre e "sem expiração"). Escrever "90 dias (escolha; nunca sem expiração)".
- A4 (recomendado) docs/identidade-agentes.md:47 · autor por `GIT_AUTHOR_*` é autodeclarado e não prova quem fez; a separação confiável é o ator do envio e do PR no GitHub (a identidade do token). Uma frase basta para o dono não tomar o `git log` como auditoria.

## Sondas

## Detalhe dos achados
- A1 · evidência `docs/identidade-agentes.md:36` e `templates/projeto/docs/engineering/identidade-agentes.md:5` ("guardado fora do repositório e fora do alcance do agente"); o desenho (`docs/propostas/bp9-identidade-agentes.md:15`) põe o token no `env` da sessão. Caminho: nenhum ataque novo; risco é o dono superestimar a barreira e relaxar escopo ou validade. Severidade baixa. Correção: uma frase nos dois arquivos. Esforço P. Dono: autor do PR.
- A2 · evidência `docs/identidade-agentes.md:44`. Caminho: nenhum; a conferência falha ou fica inconclusiva e o dono pode desistir da opção mais estreita ou aceitar sem conferir. Severidade baixa. Correção: passo 5 com um item para A e B (`gh api user`) e outro para C. Esforço P. Dono: autor do PR.
- A3 · evidência `docs/identidade-agentes.md:28` contra `docs/token-dos-agentes.md:50` (lá é escolha do dono). Severidade informativa. Correção: texto da célula. Esforço P. Dono: autor do PR.
- A4 · evidência `docs/identidade-agentes.md:47`. Caminho: qualquer um com escrita escolhe o autor do commit; o histórico do git separa por convenção, não por prova. Severidade baixa. Correção: uma frase. Esforço P. Dono: autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff e comparação com os documentos citados; varredor de segredos ausente no PATH (lacuna); o diff não traz valor de credencial, conferido à mão. CI do head citado no relatório da etapa.
