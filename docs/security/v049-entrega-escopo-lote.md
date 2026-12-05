---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-escopo-lote
commit: 4e16966c58564835dda92e4f0c2cb94349166af1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1204, volta 2)

Esta é a etapa E1.351, rodada 3. As rodadas 1 (96861a81) e 2 (0796616, reprovada pelo A4) estão no git. Li só o delta de `forge-check parecer delta` (4e08ca8a..4e16966c). No domínio entra só `bin/forge-check`, com as duas linhas novas no início de `anexo_do_brief_do_portao` (bin/forge-check:3839-3840). O teste, o mutante EA-M15 e os pareceres de review e QA ficam fora do domínio. As sondas rodaram com o `bin/forge-check` da cópia sobre o arnês `AnexoDoBriefDoPortao`, uma por vez.

CI do 4e16966c: os jobs de suíte 1, 2 e 4 a 10, instalação e catraca (conferência) passaram. A parte 3/10 reprovou só a `NeutralidadeDoNucleo`, por um termo de stack na rodada 2 deste parecer. Esta rodada reescreve o parecer sem o termo, e o diff fica só em docs/security/.

Gatilhos: controle do Forge (bin/forge-check, conferência da entrega), escopo declarado da entrega, prova de mutação.

Afrouxa: não. A guarda nova só tira um caminho do anexo: `docs/qa/bugs/` nunca é anexo do portão e segue só pela E62.1 (`bug_do_qa_na_volta`, que exige o parecer conferido). Nenhum caminho que a rodada 2 recusava passa a ser aceito.

Achados anteriores:
- A1, A2 e A3 seguem fechados (rodada 2). A guarda nova vem antes de `tipos` e de `commit_do_portao` e não altera esse código. Os 17 testes de `AnexoDoBriefDoPortao` passam, S1 a S4 e S7 inclusos.
- A4 fechado: `anexo_do_brief_do_portao` (bin/forge-check:3839) retorna None para `BUGS_DO_QA` (bin/forge-check:3936) antes de olhar o `arquivos:`. A sonda S5 agora dá rc=1, e a S6 continua rc=1. O teste `test_bug_do_qa_declarado_pelo_portao_segue_fora` cobre a S5. O mutante EA-M15 (`if False:`) cai nele: troquei a guarda numa cópia descartável e saiu rc=0 com `escopo: ok (... docs/qa/bugs/b.md (arquivos: do brief selado do portão de qa-engineer))`. A E62.1 segue intacta, com os 10 testes de `BugDoQaNaVolta` verdes.

## Sondas
- S5 · brief selado de codigo do qa-engineer (autores {agente de código, qa-engineer}); brief de QA `- arquivos: docs/qa/x.md, docs/qa/bugs/b.md`; um commit com os dois · espera: rc=1 · obtido: rc=1, `escopo: fora do declarado no brief "docs/qa/bugs/b.md"`
- S6 · controle de S5 com `- arquivos: docs/qa/x.md` só · espera: rc=1 · obtido: rc=1, `escopo: fora do declarado no brief "docs/qa/bugs/b.md"`

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei revisão estática do delta, as sondas S5 e S6 e o mutante EA-M15, aplicado só numa cópia descartável, sobre o arnês de testes do repositório (biblioteca padrão). Varredura de segredos, SAST e análise de workflows não se aplicam, porque o delta não traz segredo, workflow nem dependência.
