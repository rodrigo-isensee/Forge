---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.2
branch: melhoria/marca-0.50.2
commit: 827543219bc8cbc2169d4a8d97a6ea8d02e7aa30
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-17
---
# Parecer de devops: leva da 0.50.2 contra a main (E2.9, revalidação)

Gatilho: `.github/workflows/ci.yml` (nome do job agregador `bateria`) e scripts de controle (`bin/forge-check`, `bin/forge-contador`). Revalidação no head 827543219bc8 do PR 1575 (base `develop`), lido só o delta desde o `commit:` do parecer anterior (294ba50e): `forge-check parecer delta` informa que nenhum arquivo do domínio de devops mudou; só `tests/pesos-d4.json` (fora do domínio) e pareceres. O conteúdo de devops aprovado na leitura anterior (mudança do `ci.yml`, guardas de `bin/`) segue como estava: nenhum `Dockerfile*`, `compose*`, `.githooks/` ou IaC mudou; sem `--no-verify`, `--force`, `continue-on-error` ou `[skip ci]` novos (`R-VERIFY`); nenhum workflow escreve na `main` (`R-MAIN`); nada que custe dinheiro (`R-CUSTO`).

## A1 do parecer anterior fecha
`tests/pesos-d4.json`: `test_forge_mutante` de 235.6 s passa a 81.9 s, e entram `test_forge_mutante.Execucao` 89.0 s e `test_forge_mutante.Cobertura` 64.8 s, todos abaixo do teto de 225 s de `tests/test_pesos_teto.py`; `tests.test_pesos_teto` roda OK (2 testes) e o job `suíte (python 3.12, parte 2/10)` passa no CI do head.

## Afrouxamento real por item (rótulo `afrouxa-regra` do PR da `main`)
Critério do dono: sha só no repositório do código sela; sha inexistente nos dois segue recusado; nenhum sha aceito sem conferir que existe.

| PR | Controle | afrouxamento real | Motivo |
|---|---|---|---|
| #1563 | `ci.yml` (agregador) | não | aperta: o nome exato `bateria` só sai em `pull_request` |
| #1564 | `bin/forge-contador` | não | medida nova de leitura (`--inicio`); nenhuma recusa muda |
| #1566 | `bin/forge-check` (fala citada) | não | a fala citada nunca foi registro de decisões; as linhas `DECISÃO DO DONO` seguem cobradas |
| #1567 | nenhum (só pareceres) | não | só `docs/` |
| #1568 | `bin/forge-check` (registro de bug do QA) | não | caminho novo e mais estrito; nada antes aceito ficou mais frouxo |
| #1569 | testes e fixtures da catraca | não | a catraca não muda |
| #1570 | `bin/forge-check` (AQ-5) | sim | aceita `commit:` de commit só de parecer no PR sem código desde o merge-base (5 condições, falha fechada); decisão do dono de 17/12 (opção b) |
| #1574 | `bin/forge-check` (selo, `--codigo-em`) | não | o sha é procurado no repositório do código e exige existir e ser ancestral; inexistente nos dois segue recusado; acrescenta recusas |

afrouxamento real: sim, só no #1570, decidido pelo dono; não nos outros sete. O rótulo `afrouxa-regra` do PR da `main` cabe pelo #1570.

## CI
- ci: 827543219bc8cbc2169d4a8d97a6ea8d02e7aa30 verde

`gh pr checks 1575` (run 50125397279, `headSha` 827543219bc8): as 10 partes da suíte, instalação, mutação, `bateria (pareceres)`, `bateria (passos)`, teto de pulados, árvore já provada e catraca (conferência) em pass; fica pendente só `bateria (espera parecer)`, que espera o parecer, fora da conferência.

## Achados
- A2 (recomendado) .github/workflows/ci.yml:873 · `actionlint` e `zizmor` ausentes na estação; o nome do agregador foi lido à mão; `scripts/preparar-estacao.sh` deve instalá-los.

## Parecer
Aprovado. O A1 (CI vermelho por peso acima do teto) fecha no head 827543219bc8 com o CI verde; o delta não toca o domínio de devops.
