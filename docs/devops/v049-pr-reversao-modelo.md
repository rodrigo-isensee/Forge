---
tipo: revisao-devops
contrato: 1
pedido: v049-pr-reversao-modelo
branch: melhoria/v049-pr-reversao-modelo
commit: 4a131cb841532bb49ed307461413db167be8be91
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-08
---
# Review de devops: v049-pr-reversao-modelo

## Parecer
Aprovado no head 4a131cb8. Sem achado bloqueante.

- .github/pull_request_template.md: só texto de modelo (duas seções opcionais, cada uma com comentário de uma linha). Não é workflow: sem `permissions`, ação, segredo, `run:` ou entrada não confiável envolvidos. Nenhum workflow tocado.
- Sem trava nova nem afrouxamento: tests/catraca.py, templates/projeto/ e tests/config.json iguais à base (diff 545340c1..HEAD vazio nos três). As seções novas são opcionais e a catraca segue exigindo as obrigatórias (testes test_catraca_nao_exige_as_secoes_novas e test_catraca_segue_exigindo_as_obrigatorias).
- tests/test_forge_abrir_pr.py: o teste novo prova que o forge-abrir-pr abre o PR com o modelo do Forge e as duas seções vazias.
- Sem custo (R-CUSTO), sem continue-on-error, skip ci, check desligado ou teste pulado (R-VERIFY). Nenhuma escrita na main (R-MAIN).
- CI do head: todos os checks verdes; resta pendente só "bateria (espera parecer)", que depende deste parecer. Mudança em .github/ pode pedir o rótulo afrouxa-regra do dono (aviso ao tech-lead); o modelo não afrouxa regra, a catraca decide.

## Achados
(sem achados)

## Ferramentas
`python3 -m unittest tests.test_pull_request_modelo` (3 testes, OK) e `tests.test_forge_abrir_pr.CorpoPeloModelo` (7, OK), com FORGE_SUITE_PROCS=1; a suíte inteira roda no CI. `gh pr checks 1331` lido. actionlint não se aplica (nenhum workflow no delta).

## Custo e rollback
Sem minutos nem recurso novo. Rollback: reverter o commit; o modelo volta ao anterior.
