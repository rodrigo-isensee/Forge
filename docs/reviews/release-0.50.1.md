---
tipo: review
contrato: 1
pedido: release-0.50.1
branch: melhoria/release-0501-catraca-so-pareceres
commit: 78bf347d4bd575e67b39749fe7885bee2908fda7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: release-0.50.1, AQ-5 no PR só de pareceres (PR 1570, E3.11)

## Escopo lido
- `gh pr view 1570`: head 78bf347d, o `Revisar-sha`, base `develop`, em rascunho, rótulo `afrouxa-regra` aplicado, título com `[afrouxa-regra: AQ-5 no PR só de pareceres]`.
- `git diff --stat f38d1d3f..78bf347d`: 7 arquivos; código só em `bin/forge-check` (+65 -3), o resto é teste (`tests/test_forge.py`, classe `AQ5PrSoDePareceres`), 3 specs novas de mutante, o `de`/`para` da spec `tests/mutantes/v0479-guardas-0-47-12.json` atualizado ao passo novo e o fragmento `changelog.d/release-0501-catraca-so-pareceres.md`.
- Pedido: E3.8 e a decisão do dono de 2026-12-17 08:41 (opção 1b, desenho `staging/tl-0501-catraca/desenho.md`).

## Checklist
1. Faz o que a E3.8 pede, nem mais nem menos: o `veredito_do_parecer` só passa a recusa de `commit_de_pareceres_paralelos` por `aq5_no_pr_so_de_pareceres`; as 5 condições do desenho estão em `pr_so_de_pareceres` e `pareceres_do_pr`, nessa ordem. Sem `base`, ou fora das condições, volta o `motivo` de hoje. Workflow e `tests/catraca.py` intocados, como a 1b exige.
2. Falha fechada: aceito o AQ-5, o fluxo ainda cai em `commit_vale` para `X..head`, então código depois do `commit:` segue barrado. Toda leitura do git que falha devolve False (rev-list, diff-tree, merge-base vazio diferente de R; R None também diferente). Merge e subpasta caem em `fora_de_parecer`; D, modo não 100644 e nome fora de `NOME_DE_PARECER_DO_PR` caem no laço; `tipo_da_pasta` só conhece as pastas de `PASTA_E_REGRA`, que são as mesmas de `PASTAS_DE_PARECER`, então não há pasta aceita com `tipo:` None.
3. Legível; nomes dizem o que fazem; funções curtas (`pareceres_do_pr`, a maior, com 23 linhas). O laço de `pareceres_do_pr` relê com `--raw` os commits que `fora_de_parecer` já leu com `--name-only`: é um custo pequeno, aceito em troca de reusar a guarda existente sem mexer nela.
4. Regras com ID: o afrouxamento do AQ-5 tem a decisão do dono, o rótulo, a marca no título, o motivo e o critério de reversão no corpo (`R-DECISAO`). Neutralidade sem termo de projeto.
5. Segurança: nada vem de JSON nem de entrada externa; os argumentos do git passam com `--end-of-options` onde há ref vinda do parecer. O parecer de segurança (E3.13) responde pelos ataques; aqui não o refaço.
6. Tamanho (H1): 62 linhas líquidas de código em `bin/forge-check` (o PR declara 54 sem o comentário e a constante), um comportamento só; dentro do teto.
7. Testes e guardas: 16 testes, um por ataque aplicável (A1 a A11, A13, A14) mais o caso do PR 1567 e o git que falha, num repositório temporário com ambiente limpo. Toda linha de guarda nova tem mutante, um por operando (20 nas 3 specs), e o G5 foi atualizado; `forge-mutante --cobertura --base f38d1d3f` sem guarda sem mutante.
8. Commits limpos: 3 commits em Conventional Commits, em português (fix, perf, refactor), cada um com o pedido.
9. Pendência declarada no PR, fora deste escopo: o `parecer novo` (Z7) ainda preenche R num PR só de pareceres (ponto 4 do desenho, cartão próprio).

## Verificação à mão
- `python3 -m unittest tests.test_forge.AQ5PrSoDePareceres`: 16 testes, OK.
- `bin/forge-mutante --processos 1 --ids` com 3 mutantes (a guarda A14 de `bin/forge-check:4121` e as duas do frontmatter em `bin/forge-check:4161`): os 3 morreram.
- `bin/forge-mutante --cobertura --base f38d1d3f712f285e5cf9fedbf902d103ae346a3d`: todas as guardas cobertas.

## Parecer
Aprovado. O conserto segue a opção 1b do dono sem tocar a catraca nem o workflow, afrouxa o AQ-5 só no PR sem commit de código e mantém a recusa de hoje em qualquer outro caso. O CI do head está todo verde, com mutação das 4 specs e instalação incluídas.

- ci: 78bf347d4bd575e67b39749fe7885bee2908fda7 verde
