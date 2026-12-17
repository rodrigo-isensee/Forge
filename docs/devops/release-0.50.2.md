---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.2
branch: melhoria/marca-0.50.2
commit: 294ba50eaa5db520dcbe060e3c27eddb73a1d19f
parecer: reprovado
revisor: forge:devops-engineer
data: 2026-12-17
---
# Parecer de devops: leva da 0.50.2 contra a main (E2.3)

Gatilho: `.github/workflows/ci.yml` (nome do job agregador `bateria`) e scripts de controle (`bin/forge-check`, `bin/forge-contador`). Escopo: `origin/main..294ba50e`, head do PR 1575 (base `develop`, rascunho). Fora do `ci.yml`, nenhum `Dockerfile*`, `compose*`, `.githooks/` ou IaC mudou; nenhum workflow escreve na `main` nem publica release (`R-MAIN`); sem `--no-verify`, `--force`, `continue-on-error` ou `[skip ci]` introduzidos (`R-VERIFY`); nada que custe dinheiro (`R-CUSTO`).

## O que foi lido
- `.github/workflows/ci.yml` (PR 1563, commit 55d2b07f): só o `name:` do agregador muda. Fora de `pull_request`, o check sai `bateria (fora de PR)`; o nome exato `bateria`, o do ruleset da `develop`, só sai de rodada de PR, onde o job de pareceres roda. Aperta o portão (fecha o `bateria` verde sem parecer por `workflow_dispatch`), `needs`, `permissions`, `timeout-minutes` e ações fixadas por SHA não mudam. A mudança de workflow exige o envio pelo dono (o bot não tem o escopo `workflow`) e o rótulo `afrouxa-regra` pela catraca, que vale enquanto o arquivo protegido não muda.
- `bin/forge-check` e `bin/forge-contador`: `shellcheck` não se aplica (Python); lidas as guardas novas de selo (`shas_fora_da_base` com `codigo`, `prefixo_da_base`, `url_do_origin`), do AQ-5 (`pr_so_de_pareceres`) e do registro de bug do QA (`bug_do_qa_sem_conferida`): falham fechadas (git que falha não vale), sem rede nova, sem `eval` nem `shell=True`.
- Ferramentas: `shellcheck` presente; `actionlint` e `zizmor` ausentes na estação (A2). A leitura do diff de workflow foi manual.

## Afrouxamento real por item (rótulo `afrouxa-regra` do PR da `main`)
Critério do dono aplicado: sha só no repositório do código sela; sha inexistente nos dois segue recusado; nenhum sha aceito sem conferir que existe.

| PR | Controle | afrouxamento real | Motivo |
|---|---|---|---|
| #1563 | `ci.yml` (agregador) | não | aperta: o nome exato `bateria` só sai em `pull_request` |
| #1564 | `bin/forge-contador` | não | medida nova de leitura (`--inicio`); nenhuma recusa muda |
| #1566 | `bin/forge-check` (fala citada) | não | o caminho `docs/pedidos/<id>/fala-*.md` nunca foi registro de decisões; as linhas `DECISÃO DO DONO` seguem cobradas, e a fala inexistente sai `(ausente)` sem ler. Leitura limítrofe: a citação deixa de reprovar, mas não passa a valer como decisão |
| #1567 | nenhum (só pareceres) | não | só `docs/` |
| #1568 | `bin/forge-check` (registro de bug do QA) | não | caminho novo e mais estrito: cada commit que muda o registro traz parecer de QA com `commit:` igual a Revisar-sha selado de QA da branch, fora da base e ancestral; nada antes aceito ficou mais frouxo |
| #1569 | testes e fixtures da catraca | não | a catraca não muda |
| #1570 | `bin/forge-check` (AQ-5) | sim | o AQ-5 aceita `commit:` de commit só de parecer no PR sem código desde o merge-base (5 condições, falha fechada); recusado antes; decisão do dono de 17/12 (opção b) |
| #1574 | `bin/forge-check` (selo, `--codigo-em`) | não | o sha da cópia do parecer é procurado no repositório do código e exige existir e ser ancestral do Base-sha ou da branch dele (`e_ancestral`); inexistente nos dois segue recusado; acrescenta recusas (origin igual ao do controle) |

afrouxamento real: sim, só no #1570 (AQ-5 no PR só de pareceres), decidido pelo dono. afrouxamento real: não nos outros sete. O rótulo `afrouxa-regra` do PR da `main` cabe pelo #1570; o do #1574 não é afrouxamento pelo critério do dono.

## CI
`gh pr checks 1575` no run 50118478715 do `294ba50e`: `suíte (python 3.12, parte 2/10)` e o agregador `bateria` em fail; instalação, mutação, catraca, verificações e as outras 9 partes em pass. Causa já provada no review E2.1 (A1): `tests/pesos-d4.json` regravado põe `test_forge_mutante` acima do teto de `tests/test_pesos_teto.py:31`. Sem CI verde no `Revisar-sha`, nenhuma linha `ci:` e nenhum aprovado (G3). O head do PR avançou depois (88d48dbb, só pareceres de review e QA); o run novo estava pendente na leitura.

## Achados
- A1 (bloqueante) tests/pesos-d4.json:227 · o CI do 294ba50e está vermelho (suíte 2/10 e `bateria`): `test_forge_mutante` pesa 235.6 s, acima do teto de 225 s de `tests/test_pesos_teto.py:31`; é o A1 do review E2.1. Dividir o módulo e regravar os pesos, e só então revalidar o devops.
- A2 (recomendado) .github/workflows/ci.yml:873 · `actionlint` e `zizmor` ausentes na estação, o nome do agregador foi lido à mão; `scripts/preparar-estacao.sh` deve instalá-los.

## Parecer
Reprovado só pelo CI vermelho do `Revisar-sha` (A1, defeito provado, `R-REVIEW`). O conteúdo de devops da leva (a mudança do `ci.yml` e o controle de afrouxamento) está de acordo: na volta, leio só o delta e aprovo com `ci:` verde do novo head.
