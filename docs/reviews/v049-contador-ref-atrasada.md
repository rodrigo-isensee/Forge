---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-contador-ref-atrasada
commit: 92b1eec50224fba50379889aa5617bc67b372adc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.352, código do E1.348, cartão CONTADOR-REF-ATRASADA-SILENCIO, PR 1206)

## Achados
- A1 (recomendado) bin/forge-contador:66 · Com expressão de revisão (`develop~0`, `develop^0`), o `--symbolic-full-name` sai vazio e o aviso não aparece, mesmo atrás da origin/develop; a linha "contou" sai. Fora do cartão (ramo local), vale cartão depois do merge.

## Parecer
Aprovado no 92b1eec5 (rodada 1, E1.352). Diff `32df55bf..92b1eec5`: `bin/forge-contador` (+17 linhas de código, 4 da docstring), `tests/test_forge_contador.py` (+60), `tests/mutantes/v049-contador-ref-atrasada.json` (novo) e o fragmento `changelog.d/v049-contador-ref-atrasada.md`.

- Escopo: um comportamento só, o do cartão. `conferir_ref` roda só com `--ref` (também com `--por-dia`), escreve no stderr a ref e o sha contados e, se a ref é ramo local e `refs/remotes/origin/<ramo>` existe, conta `sha..remota` sem rede e avisa com 1 ou mais. Bem abaixo do teto H1.
- Contrato do stdout: o V4 do `bin/forge-fechar` (linha 1913, `--ref refs/remotes/origin/develop`) captura só o stdout; nesse caso o nome simbólico é `refs/remotes/origin/develop`, a remota montada não existe e não há aviso, só a linha "contou" no stderr. `forge_estado.py` chama sem `--ref`, intocado. `tests.test_fechar_corte` 33 OK no 92b1eec5.
- Erros: ref inexistente cai no `rev-parse --verify` antes de qualquer saída e vira `Erro` rc=2 com o motivo do git (teste próprio). Sonda própria: `--ref <sha40>`, `--ref HEAD` e `--ref develop~0` num repositório sem origin dão rc=0, a linha "contou" e a contagem; sem exceção.
- Guardas do diff: 3 linhas (`if existe(...)`, `if atras > 0`, `if a.ref`), um mutante por linha (M1 a M3), cada um com teste de comportamento do ramo; `forge-mutante` no 92b1eec5: M1, M2 e M3 morreram. M2 prende a borda de 1 commit atrás.
- Testes: os 6 de `RefAtrasada` usam repositório real (clone e fetch), sem falso de git; afirmam o stderr inteiro nos casos com e sem aviso, e o stdout igual ao de antes. `tests.test_forge_contador` 53 OK no 92b1eec5.
- R-NEUTRO: nada de projeto; mensagens citam só git e a ferramenta.
- Commit: um só, Conventional Commits em português, com o critério de reversão no PR.
- PQ do autor: 53 OK, mutantes mortos e pre-push dos afetados rc 0, conforme o corpo do PR; conferi os dois primeiros acima.

- ci: 92b1eec50224fba50379889aa5617bc67b372adc verde
- suíte: 92b1eec50224fba50379889aa5617bc67b372adc rc=0 módulos=test_forge_contador,test_fechar_corte
