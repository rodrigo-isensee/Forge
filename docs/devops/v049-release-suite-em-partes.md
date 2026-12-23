---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-release-suite-em-partes
commit: e64c7ae7511a9054b26b36d9f4be5004f1c1942e
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-23
---
# Review de devops: a suíte da release em 10 partes (PR 1684, E1.3487)

## Achados

- A1 (recomendado) .github/workflows/release.yml:104 · os pulados das partes duram 1 dia: depois disso, "Re-run failed jobs" que só refaça o teto não acha os artefatos e reprova (falha fechada). Passado 1 dia, usar "Re-run all jobs".
- A2 (recomendado) .github/workflows/release.yml:9 · a v0.50.5 está na main sem tag e este conserto não a publica: o run 51364193020 repete o workflow antigo e a árvore não tem prova. Registrar que ela sai dentro da próxima versão.
- A3 (recomendado) scripts/preparar-estacao.sh:124 · actionlint e zizmor não estão instalados nesta estação; rodaram verdes no CI do head revisado. Rodar o preparo da estação.

## Detalhes
**Aprovado.** Afrouxamento real: **não**. O PR leva o rótulo `afrouxa-regra` porque muda um arquivo protegido. As 10 partes cobrem a suíte com o mesmo preparo e a mesma divisão do push na develop, o teto de pulados passa a valer na release, e a publicação continua presa aos testes. O prazo de 25 min num job vira 15 min por parte: nenhum teste sai. As asserções antigas que mudaram (`tests/test_ci_local.py`, `tests/test_forge.py`, `tests/test_suite_partes.py`) acompanham o novo desenho e guardam o mesmo: partes só rodam sem prova, token só na árvore e na publicação, escrita só no `release`.

- ci: e64c7ae7511a9054b26b36d9f4be5004f1c1942e verde

Run 51400329538 (tentativa 2) e catraca do mesmo sha em success. Os passos `actionlint` e `zizmor` (severidade média ou maior) rodaram e passaram no job `bateria (passos)`. À mão: `SuiteEmPartesNaRelease`, `CI`, `FiacaoDoCI` e `LeituraDosWorkflowsTest`, 52 testes OK.

### Grafo no push na main
`arvore` (5 min) → `partes` (10 pernas, 15 min cada, `fail-fast: false`) → `pulados` (5 min) → `testes` (5 min, `always()`, sem permissão) → `release` (5 min, `contents: write`).

| Caso | partes e pulados | testes | release |
|---|---|---|---|
| árvore provada | pulados | success | roda |
| sem prova, tudo verde | success | success | roda |
| uma parte vermelha, cancelada ou fora do prazo | partes sem success; pulados pulado | falha | pulado |
| teto de pulados vermelho ou artefato faltando | pulados failure | falha | pulado |
| `arvore` falha ou estoura o prazo | pulados | falha | pulado |
| run inteiro cancelado | cancelados | roda pelo `always()` e falha | pulado pelo `!cancelled()` |

- **`if` do `release`:** `!cancelled() && needs.testes.result == 'success'` é necessário. Sem função de status, o `success()` implícito olha a cadeia toda e as partes puladas (árvore provada) pulariam a publicação.
- **Parte cancelada:** as outras 9 seguem, o run fica vermelho e nada é publicado.
- **Novo push na main no meio:** o `release.yml` não tem `concurrency`, então os dois runs seguem independentes, cada um no seu sha, e nenhum cancela o outro. O `obsoletas.yml` só cancela runs do `ci.yml` de PR. Isso é igual a antes, com janela menor. Não se deve pôr grupo de concorrência aqui sem cuidado: o GitHub descarta o run pendente do grupo e a versão dele ficaria sem publicar.
- **Artefatos:** um arquivo por parte (`pulados-release-<n>`), baixado só do run corrente, sem token nem `run-id`; `if-no-files-found: error` e soma que exige as 10 partes.
- **Limite do que se provou:** o workflow só dispara no push na main, então o grafo não foi executado de ponta a ponta. O passo do agregador é executado pelo teste; os `if` e `needs` são conferidos por texto. O primeiro merge na main é a primeira execução real.

### Se a publicação falhar depois do merge na main
Nunca `gh release create` nem envio de tag à mão: os dois passam por fora da trava.

1. Ler o job que falhou e o log. Rerun só com o motivo escrito (`R-CUSTO`).
2. **Falha de infraestrutura** (apt, rede, runner, prazo sem teste vermelho): "Re-run failed jobs" no mesmo run, que mantém o sha e a trava. Depois de 1 dia, "Re-run all jobs" (A1). O rerun com artefatos de tentativa anterior não foi ensaiado aqui.
3. **Falha só no job `release`:** repetir o job. Se a release já foi criada e a falha foi depois, a repetição sai em "já existe" e a marca sem guarda não é criada; isso é conservador (a guarda segue exigida) e não se corrige à mão.
4. **Teste vermelho ou defeito no workflow:** o rerun repete o mesmo arquivo. Consertar por `melhoria/*` → `develop` → `homolog` → `main`, com versão nova (o `conferir-release.py` exige número maior); a que falhou fica sem tag.
5. **A v0.50.5 (A2):** a árvore da main (`b983678`) só é igual à do commit `43f5d822`, que não tem run de push na develop. Recomendação: deixá-la sem tag e publicar o conteúdo na próxima versão. A escolha é do dono.

## Custo e rollback
Repositório público com runner padrão `ubuntu-26.04`: sem custo em dinheiro, nenhum recurso novo. Com a árvore provada, o run fica curto como antes. Sem prova, são cerca de 57 min de runner somando as partes (medida do PR: de 4 a 9 min por parte, folga sobre os 15) e cerca de 10 min de relógio, contra um job que estourava os 25 min.

Volta: reverter o commit do `release.yml` pelo mesmo fluxo, com versão nova. Quem usa o Forge segue na última tag publicada enquanto uma release não sai. Não há migração nem estado a desfazer.
