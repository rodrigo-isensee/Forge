---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ci-item-recusa-nenhum
commit: 3e8610437f4c4b96fb8307a868f42b1ac0bd53e1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (PR 1367, CI-ITEM-ACEITA-NENHUM-NO-PARECER, E1.1215)

- ci: 3e8610437f4c4b96fb8307a868f42b1ac0bd53e1 verde

## Gatilhos
Gatilhos: controle do Forge (bin/forge-check `cmd_pr`, que a catraca do CI chama no modo `pareceres`, tests/catraca.py:2554).

## Escopo lido
Diff `9e5c478d..3e861043`: bin/forge-check (1 linha), bin/forge-testes (mapa), tests/test_ci_item_recusa_nenhum.py, tests/test_forge_check_pr.py (fixture `REVIEW`), tests/mutantes/v049-ci-item-recusa-nenhum.json, fragmento do changelog. Relidos: `validar_documento` (bin/forge-check:302-330), `achados_do_parecer` e `problemas_do_bloco` (bin/forge-check:5062-5153), `cmd_pr` (bin/forge-check:2272-2330), o modo `pareceres` da catraca (tests/catraca.py:2380-2393, 2540-2560) e o passo do CI (.github/workflows/ci.yml:715-736).

## Conclusão
Aprovado. A mudança só aperta: na branch de trabalho, o bloco `## Achados` do parecer passa ao estrito.
- Escapar do estrito parecendo promoção: `de_trabalho` é falso só com a branch exatamente `develop`, `homolog` ou `main` (bin/forge-check:2285, `BASES_DO_FLUXO`). Sonda local com a fixture do teste novo: `Develop`, `origin/develop`, `refs/heads/develop`, `develop/x` e `promocao/1.2.3` caem no estrito e, sem parecer com aquele `branch:`, reprovam por ausência; só os três nomes exatos ficam fora. No CI o ramo é o `head_ref` do GitHub (ci.yml:736); head `develop`/`homolog`/`main` do próprio repositório são branches protegidas (R-MAIN), e o fork homônimo é recusado antes (tests/catraca.py:2384). A promoção aceita (`promocao_aceita`, tests/catraca.py:2541) já saía antes do `cmd_pr`, como hoje. A base não escolhe o modo: trocar `--base` não muda `de_trabalho`.
- Não-estrito mais frouxo: não. O padrão de `validar_documento` segue `estrito=False` (bin/forge-check:302) e o ramo sem branch de trabalho chama a mesma função com o mesmo valor de antes; `pareceres_que_nao_aprovam` da catraca não mudou. Sem branch explícita, `branch_da_ref` acha a branch de trabalho do HEAD e aplica o estrito (sonda: `None` deu a linha de reprovação).
- Pareceres antigos: a `viol` usada é só a do parecer escolhido em `da_branch`; os de outras branches do pedido são validados e descartados. Teste `test_sem_branch_de_trabalho_segue_o_modo_de_hoje` e mutante M2.
- Forja do "Nenhum.": cabeçalho `## Achados ` com espaço final também é bloco (`CABECALHO_ACHADOS`, bin/forge-check:4968); a linha nova não casa `LINHA_DE_ESPERA` (tests/catraca.py:160), logo é vermelho, não espera.
- Fixture `REVIEW` (tests/test_forge_check_pr.py:300): a prova `- ci:` saiu do bloco; `PROVA_DO_CI` lê o texto inteiro (`re.M`), e a sonda mostrou que o `- ci:` dentro do bloco agora reprova na branch, comportamento correto pelo modelo. Não esconde caso.
- Custo do corpus dos hooks: `achados_do_parecer` já era chamado nos dois modos (bin/forge-check:328); o estrito só muda a condição de retorno (bin/forge-check:5150). Nenhum git ou leitura a mais.
- Teste novo rodado aqui: `python3 -m unittest test_ci_item_recusa_nenhum`, 3 testes OK. CI do head lido por check-runs do sha: tudo `success` ou `skipped`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do código, sondas locais com a fixture do teste (sem rede), `gh api` de check-runs. Ferramentas de varredura não se aplicam a uma linha de controle.
