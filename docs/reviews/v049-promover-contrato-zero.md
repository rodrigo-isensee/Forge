---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-promover-contrato-zero
commit: c5f0ad2e84283ff78356bee78de2666a02d5c739
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2126, código do E1.1685/E1.2119, PR 1481)

## Achados
- A1 (recomendado) scripts/promover-homolog.py:90 · O frontmatter() do promover tira o espaço da chave: ` contrato: 0` (indentado) sem parecer sai da conta, e o ler_frontmatter do forge-check não lê a chave e cobra o contrato 1. Mais frouxo que o forge-check só nesse caso; o forge-check docs do CI barra antes. Cartão: chave só no início da linha.

## Sondas

## Parecer
Aprovado no c5f0ad2e (rodada 1, E1.2126).

- Escopo: `git diff origin/develop...c5f0ad2e` e `git diff origin/develop c5f0ad2e` dão o mesmo resultado, 4 arquivos, +86: `scripts/promover-homolog.py` (+2, um `elif` em `conferir_pareceres`), `tests/test_promover_homolog.py` (+46), `tests/mutantes/v049-promover-contrato-zero.json` e o fragmento `changelog.d/v049-promover-contrato-zero.md`. Merge-base igual ao Base-sha 26cb48a8 (a develop atual). O merge c5f0ad2e não resolveu conflito (`git show --remerge-diff` vazio): sem sobra da base. Um comportamento, 2 linhas de código, bem abaixo do teto H1.
- Comportamento: `contrato` exatamente `0` no frontmatter e sem o campo `parecer` vai à lista fora da conta, antes do `campos is None`, como o `validar_documento` do `forge-check`. Com `parecer` presente (reprovado ou vazio), segue parando: mais estrito que o `forge-check`, que ignora todo `contrato: 0`; divergência escrita no PR e coberta por teste. Contrato 1 reprovado inalterado. Não afrouxa a regra do R-REVIEW sobre o parecer real: um parecer pelo contrato vigente traz `contrato: 1` e `parecer`.
- Equivalência dos leitores (sonda própria, os dois módulos lado a lado): `contrato:0`, `contrato: 0\r` e chave repetida terminando em `0` dão o mesmo veredito nos dois; só a chave indentada diverge (A1, recomendado: o CI já barra o documento).
- Testes: os 4 novos usam o repositório real do `Promover` com `--dry-run` e afirmam rc e mensagem: o caso feliz (rc 0 e `fora da conta: docs/reviews/antigo.md`), parecer reprovado e vazio (rc 1), `contrato: 0` só no corpo, `00`, `0 x` e `Contrato: 0` (rc 1), e o `.txt` e o `_*.md` seguem ignorados. Teste de comportamento do ramo de falha, não leitura da fonte.
- Mutantes de `tests/mutantes/v049-promover-contrato-zero.json` (três sobre a guarda de `scripts/promover-homolog.py:133`: tirar a condição do `parecer`, aceitar prefixo `0`, desligar o ramo): o `bin/forge-mutante` recusou pela carga da máquina (load1/nproc acima do teto, nada executado); rodei os três à mão, cada âncora uma vez no arquivo, só os testes declarados, ambiente limpo, arquivo restaurado (`git status` limpo): os três morrem (falhas 2, 2 e 1). `bin/forge-mutante --cobertura --base 26cb48a8`: linha 133 coberta; `--conferir`: trechos no lugar.
- R-NEUTRO: nada de projeto. Commits em Conventional Commits em português (`fix(promover)` e o `chore(merge)` da base, que entra uma vez, R-FLUXO). R-CUSTO: nada pago. Classe C: QA e revisão de segurança no mesmo head seguem pendentes, fora deste parecer.

- ci: c5f0ad2e84283ff78356bee78de2666a02d5c739 verde
- detalhe: `gh pr checks 1481` no c5f0ad2e (run 49262314017, conclusão success), todos pass ou skipping, só `bateria (espera parecer)` pendente.
- suíte: c5f0ad2e84283ff78356bee78de2666a02d5c739 rc=0 módulos=test_promover_homolog
- detalhe: `python3 -m unittest tests.test_promover_homolog` 72 OK na cópia de revisão.
