---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-doc
commit: 69edc0fa00bac7d20eac0938fe4cd00cad6f6809
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049-auditoria-testes-doc (PR 1415, E1.1620, rodada 2)

- ci: 69edc0fa00bac7d20eac0938fe4cd00cad6f6809 verde

Rodada 1 (aprovado em a5e46a5c, A1 recomendado) fica no git, commit 00cbaabd. Delta lido: `forge-check parecer delta` de a5e46a5c até o head dá "nenhum arquivo do domínio mudou"; a volta E1.1640 (69edc0fa) só toca `docs/qa/auditoria-testes-2611.md` (frontmatter, linhas dos 2.770 runs e dos pesos com fonte e filtro, célula T-9), relida inteira no diff. Os commits depois dela (616340ed, 011f7fcd) são só os pareceres de review e QA.

Gatilhos: nenhum no diff (só documento); a T-9 do conteúdo toca controle de segurança dos hooks.

## Estado dos achados anteriores
- A1 (recomendado): corrigido. `docs/qa/auditoria-testes-2611.md:97` marca T-9 como controle de segurança, diz que perde defeito no CI, cita os pisos por família (`pasta-*` 50, `texto-*` 30, `atualiza-*` 5, `heredoc-interpretador-*` 36, `heredoc-dado-*` 10, conferidos em `tests/test_hooks_parecer_pasta.py:26-66`; opaco em `tests/test_hook_destino_opaco.py:25`; repo em `tests/test_hooks_parecer_repo.py:33`), exige mover o piso para teste que siga no CI antes de tirar e põe "só com decisão do dono" (`R-DECISAO`).

## Ataques do brief no delta
1. Segredo, token, caminho de home, host interno ou dado de projeto: não explorável; busca por padrões no diff a5e46a5c..69edc0fa sem ocorrência; o texto novo traz só datas, contagens, um filtro de consulta de runs e nomes de testes.
2. Remoção de teste de controle de segurança ou de regra protegida: não explorável; nada é tirado (`git diff --name-status 711643cd 69edc0fa` só com documentos), e a T-9 agora pede decisão do dono e o piso movido antes.
3. Arquivo fora do escopo (hook, workflow, script): não explorável; o delta só toca o relatório e os pareceres em `docs/`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, busca por padrões e leitura; detector de segredos e SAST fora do PATH (lacuna do ambiente, mitigada pelo diff só de texto lido inteiro).
