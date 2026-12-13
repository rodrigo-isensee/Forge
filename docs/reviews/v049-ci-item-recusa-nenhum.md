---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ci-item-recusa-nenhum
commit: 3e8610437f4c4b96fb8307a868f42b1ac0bd53e1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1213, PR 1367, cartão CI-ITEM-ACEITA-NENHUM-NO-PARECER)

## Achados
- A1 (recomendado) tests/mutantes/v049-ci-item-recusa-nenhum.json:1 · o log de prova do autor (forge-mutantes-melhoria-v049-ci-item-recusa-nenhum.log) não existe no TMPDIR; o corpo do PR diz M1 e M2 mortos sem saída citada; rodar com --log no próximo item
- A2 (recomendado) tests/test_ci_item_recusa_nenhum.py:28 · o nome promete "bloco vazio ou com achado" e o teste só grava o achado no formato; o bloco vazio fica coberto pelo REVIEW de test_forge_check_pr.py (prova=""), não aqui

## Sondas

## Parecer
Aprovado. Diff 9e5c478d..3e861043: 1 linha de código em `bin/forge-check` (`cmd_pr`, `validar_documento(..., estrito=de_trabalho)`), teto H1 folgado, um comportamento.

- Faz o que o cartão pede: na branch de trabalho, o `problemas_do_bloco` passa a cobrar o bloco `## Achados` sem achado lido, e a linha "- Nenhum." vira `achados: linha do bloco ## Achados fora do formato`, a mesma do `docs --base`.
- Promoção sem o estrito: `de_trabalho` é falso para branch vazia ou em `BASES_DO_FLUXO`; o legado do pedido segue no modo de hoje. Coberto por `test_sem_branch_de_trabalho_segue_o_modo_de_hoje` (mutante M2, `estrito=True`, o derruba). Na branch de trabalho, a `viol` usada é só a do parecer escolhido em `da_branch`; pareceres de outras branches do mesmo pedido são validados no estrito mas descartados, então não reprovam.
- Fixture `REVIEW` de `tests/test_forge_check_pr.py:300`: a prova `- ci:` sai do `## Achados` para o `## Parecer`. Não esconde caso: `PROVA_DO_CI` e `PROVA_DO_CI_VIA` leem o texto inteiro (`re.M`), sem depender da seção; e o `## Achados` vazio que sobra exercita agora, no estrito, o caso "bloco presente sem linha", que deve passar.
- Custo do corpus dos hooks: o `estrito` só troca a condição de retorno do `problemas_do_bloco`, que já recebia os erros do `achados_do_parecer`; nenhuma leitura nem chamada de git a mais. A primeira forma (segunda validação) saiu no commit 63bdc7d.
- Guardas: uma linha mudada, dois mutantes declarados (um por direção), cada um com teste de comportamento do ramo; `bin/forge-testes` põe o teste novo no mapa `FORGE_CHECK`.
- Teste novo rodado aqui: `python3 -m unittest test_ci_item_recusa_nenhum` (em tests/), 3 testes, OK.
- Mutante: `bin/forge-mutante tests/mutantes/v049-ci-item-recusa-nenhum.json --processos 1` recusou pela carga ("load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado"); não rodei à mão. Log do autor ausente (A1). Pela leitura, M1 (`estrito=False`) faz o `problemas_do_bloco` devolver [] sem achado lido e o teste 1 espera 1 linha; M2 faz o teste 3 achar 1 linha onde espera nenhuma.
- Changelog: fragmento `changelog.d/v049-ci-item-recusa-nenhum.md`, `### Corrigido`, sem tocar `CHANGELOG.md`.
- Rótulo `afrouxa-regra`: a mudança aperta a catraca, não afrouxa; o check `catraca (espera rótulo)` fica com o dono, fora deste parecer.
- CI do head (gh pr checks 1367, runs 48360443156 e 48360560374, headSha conferido): tudo verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho.

- ci: 3e8610437f4c4b96fb8307a868f42b1ac0bd53e1 verde
