---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-reverte-1432
commit: ffc8a50407fa4a262ecf5afa85a83d4b9f1194e0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (E1.1829, PR 1444, reversão do PR 1432, head ffc8a504)

Gatilhos: controle do CI (modo pareceres de `tests/catraca.py`, arquivo protegido), afrouxamento de portão (R-CONFORMIDADE, R-QA) pela decisão do dono de 13/12.

## Resumo
Primeira rodada, intervalo `506a8c88...ffc8a504` (2 commits, 11 arquivos). Depois de ffc8a504 não há commit (`gh pr view 1444`: headRefOid ffc8a504).

- ci: ffc8a50407fa4a262ecf5afa85a83d4b9f1194e0 verde

**É o estado de antes do PR 1432.** `git diff 506a8c88^1 ffc8a504` mostra só `changelog.d/v049-reverte-1432.md` (+2). Toda a árvore restante é idêntica ao primeiro pai do merge (4a108a57, a `develop` antes do PR 1432). A `develop` não andou depois de 506a8c88, então nada posterior depende do que sai.

**O que reabre.** Volta o cartão CATRACA-APROVADO-FORJADO-SEM-AUTORIA, descrito na ADR 0019 (Emenda CA, `docs/adr/0019-parecer-como-status.md:146`). No CI, `pareceres_que_nao_aprovam` volta a aceitar o `parecer: aprovado` do arquivo sem conferir a publicação (`tests/catraca.py:2443`). Com isso, quem faz push na branch, por exemplo uma sessão ou um token fora dos hooks, grava `docs/<pasta>/<pedido>.md` aprovado e o job `pareceres` fica verde. Antes do PR 1432 valia esse mesmo estado, e os controles que restam são os mesmos:
- o hook `conformidade` reserva a escrita por papel (`hooks/conformidade.py`);
- o `forge-check pr`, com o registro de autoria, confere a autoria na sessão (`bin/forge-check:3853` diz que, sem registro, o CI não confere);
- o merge na `develop` é do `tech-lead`;
- a `main` só recebe o PR `homolog` → `main` mesclado pelo dono (R-MAIN).

Não há caminho novo além do que o PR 1432 fechou.

**Plano B previsto.** A ADR 0019 (`:164`) já manda "reverter o PR-4 (o PR-1 fica dormente)" quando PRs legítimos ficam em espera no job `pareceres`. Aqui, o `publicar` em clone recusa por autoria (M9.1), e a decisão do dono de 13/12 registra que nenhum PR junta. A reversão confere com a ADR:
- `conferir_publicacao` (PR-1) segue em `tests/catraca.py:2453`, sem chamador;
- os testes dela seguem em `tests/test_catraca_autoria.py` e `tests/test_ci_workflow.py:335`;
- o passo de publicações do `ci.yml` (PR-2) segue lá.

**Workflow compatível.** O passo pareceres só passa `--publicacoes` se o `--help` do script da base o declara (`.github/workflows/ci.yml:739`). Com a base revertida, o argumento não vai, e não há erro de argumento. O script segue rodando sem token (`ci.yml:741`).

**Testes.** Saem 3 specs de mutante e 8 guardas da conferência (a cobertura do Controlador dá rc=1, esperado). Todas pertencem ao código que sai, e nenhuma guarda de antes do PR 1432 perde cobertura, porque a árvore volta inteira.

**A exigência precisa voltar.** Com ela fora, a autoria do parecer que aprova volta a depender só da sessão. A volta do PR-4, depois do conserto do registro de autoria em clone, é o que fecha o cartão de novo. O pedido precisa da etapa que a acompanhe.

## Riscos aceitos e ferramentas
Risco reaberto: CATRACA-APROVADO-FORJADO-SEM-AUTORIA. Ele foi aceito pela decisão do dono de 13/12 ('1 sim', a reversão com [afrouxa-regra: R-CONFORMIDADE R-QA]) e pelo critério de reversão já aprovado na ADR 0019, Emenda CA. O rótulo `afrouxa-regra` é do Jarvis.

Ferramentas:
- leitura estática do diff, de `tests/catraca.py` e do `ci.yml:674-746`;
- `tests.test_catraca.ParecerReprovadoBarraSempre` e `EsperaNaoEVermelho` rodados aqui no ffc8a504: 72 OK;
- CI pelos checks do head (runs 49140502781 e 49145701999, headSha ffc8a504, `success`): suíte 1 a 10/10, baterias, `instalação (python 3.14)` (e2e), `catraca (conferência)` e teto de pulados em `pass`. Pendente só `bateria (espera parecer)`, que espera os pareceres.

Lacuna: gitleaks, zizmor e actionlint fora do PATH, não instalados (R-CUSTO). O diff só apaga código e testes e acrescenta um fragmento de changelog, sem segredo.
