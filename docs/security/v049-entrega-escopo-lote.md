---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-escopo-lote
commit: 4e08ca8ab0c3e4816748d403d0e7ef39fcfa48d4
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1204, volta 1)

Esta é a etapa E1.343, rodada 2. A rodada 1 (96861a81, reprovada) está no git. Li só o delta `forge-check parecer delta` de 55392f8f..04373d88. No domínio entra apenas `bin/forge-check`: a docstring da linha 123 e as linhas 3833-3892 (`anexo_do_brief_do_portao`, `em_subpasta`, `na_raiz`, `arquivos_do_brief`, `coberto_pelos_arquivos` e `commit_do_portao`). Os testes, as specs e o fragmento ficam fora do domínio. O commit 04373d88 traz só o parecer de review. As sondas rodaram com o `bin/forge-check` da cópia, sobre o arnês `AnexoDoBriefDoPortao`, uma por vez.

- ci: 04373d8887b6d003afc8922ec4de5bd117fe657d verde

No head do PR, todos os jobs de suíte (10/10), instalação, bateria, catraca e teto de pulados passaram. O código é o mesmo do 4e08ca8a, já que o delta até o head é só `docs/reviews/`. Ficam pendentes os dois checks que esperam o parecer e o rótulo do dono.

Gatilhos: controle do Forge (bin/forge-check, conferência da entrega), escopo declarado da entrega, prova de mutação.

Afrouxa: sim. O anexo agora barra o oráculo, o pedido, a autoria, o código e o aceite. Ainda deixa passar o registro de bug do QA quando o qa-engineer é autor da volta, caso que a E62.1 reprova (S5 contra o controle S6).

Achados anteriores:
- A1 fechado: `arquivos_do_brief` (bin/forge-check:3873) lê só a linha `- arquivos:`. Na sonda S1, o brief sem essa linha que cita bin/outro dá rc=1.
- A2 fechado: `tipos` (bin/forge-check:3841) limita o anexo à subpasta da pasta do tipo do portão. Na sonda S2, o oráculo declarado e reescrito dá rc=1. O pedido, a autoria e o código ficam fora da pasta e não passam. O aceite segue fora (S7: rc=1).
- A3 fechado: `commit_do_portao` (bin/forge-check:3886) exige o parecer na raiz da pasta no mesmo commit. Na sonda S4, a ameaça reescrita num commit só dela dá rc=1. Mesmo com o glob `*` no `arquivos:`, o código no commit do portão segue fora (S8: rc=1).

## Achados
- A4 (bloqueante) bin/forge-check:3841 · o anexo aceita docs/qa/bugs/ (subpasta de docs/qa): com o qa-engineer autor da volta, o bug que a E62.1 reprova (bug_do_qa_na_volta sem o parecer conferido) sai ok pelo arquivos: do brief de QA, num commit com o parecer de QA (S5; sem o bug no arquivos: dá rc=1, S6)

## Sondas
- S1 · brief de segurança selado sem `- arquivos:`, Entregar `revisar bin/outro`; commit do autor só de bin/outro; forge-check entrega · espera: rc=1 · obtido: rc=1, `escopo: fora do declarado no brief "bin/outro"`
- S2 · `- arquivos: docs/security/x.md, tests/test_oraculo_exemplo.py`; commit do autor só do oráculo; forge-check entrega · espera: rc=1 · obtido: rc=1, `escopo: fora do declarado no brief "tests/test_oraculo_exemplo.py"`
- S4 · brief de segurança com a ameaça no arquivos:; commit do autor só de docs/security/ameacas/m.md · espera: rc=1 · obtido: rc=1, `escopo: fora do declarado no brief "docs/security/ameacas/m.md"`
- S5 · brief selado de codigo do qa-engineer (autores {node-backend, qa-engineer}); brief de QA `- arquivos: docs/qa/x.md, docs/qa/bugs/b.md`; um commit com os dois · espera: rc=1 · obtido: rc=0, `escopo: ok (declarado no brief: docs/qa/bugs/b.md (arquivos: do brief selado do portão de qa-engineer))`
- S6 · controle de S5 com `- arquivos: docs/qa/x.md` só · espera: rc=1 · obtido: rc=1, `escopo: fora do declarado no brief "docs/qa/bugs/b.md"`

## Detalhe dos achados
S3 (o controle do oráculo sem brief de portão) deu rc=1. S7 (o aceite no `arquivos:`, gravado com o parecer) e S8 (`- arquivos: docs/security/x.md, *` e um commit do portão com bin/outro) também deram rc=1.

**A4** (média; esforço P; dono: autor do PR). Evidência: `bin/forge-check:3841` aceita qualquer subpasta de `docs/qa`, e `docs/qa/bugs/` é uma delas (`BUGS_DO_QA`, bin/forge-check:3934). O `declarado` (bin/forge-check:12035) entra no ramo final de `linhas_de_entrega`, depois que `bug_do_qa_na_volta` (bin/forge-check:4184) recusou. Caminho de ataque: o qa-engineer é autor de uma volta (brief selado de codigo) e o brief de QA da branch declara o registro de bug no `arquivos:`. Ele grava ou reescreve o bug, por exemplo "corrigido", junto de um parecer de QA. A E62.1 com a E50.6 manda exigir o blob do `parecer conferido` do Jarvis, e o anexo passa sem esse blob (S5 rc=0 contra S6 rc=1). O brief da etapa pedia que o anexo não deixasse passar bugs, e a alternativa da rodada 1 (A2) já listava `docs/qa/bugs/`. Correção mínima: em `anexo_do_brief_do_portao`, retornar None também para `BUGS_DO_QA`, com `nome.startswith((ACEITES_DO_USUARIO, BUGS_DO_QA))`, para que o bug siga só pela E62.1. Na volta, entram um teste com S5 (rc=1) e o mutante dessa guarda.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei revisão estática do delta e as sondas S1 a S8 sobre o arnês de testes do repositório (biblioteca padrão). Varredura de segredos, SAST e análise de workflows não se aplicam: o delta não traz segredo, workflow nem dependência.
