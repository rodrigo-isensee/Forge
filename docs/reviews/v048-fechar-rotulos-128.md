---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-rotulos-128
commit: e7948ecb9f25edb9afd25f75b443141a1829e01d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 · FECHAR-ROTULOS-MERGE-BASE-128 (E14.554), PR #1037, 1ª rodada (E14.567)

Base-sha `e79af4490a9c7ac213bb5a48ecf3380d797ca370`. O diff tem 5 arquivos: `bin/forge-fechar` +19/-5, `tests/test_fechar_corte.py`, a spec nova, a spec realinhada e o fragmento do changelog. Um comportamento só, dentro do teto H1.

## O que foi conferido
- ci: e7948ecb9f25edb9afd25f75b443141a1829e01d verde
- Run 46309408380 no Revisar-sha concluído `success`: suíte 1/5 a 5/5, teto de pulados, bateria (python 3.14, passos, verificações longas), instalação, catraca (conferência) e árvore já provada.
- Testes afetados, rodados à mão: `tests.test_fechar_corte.Corte.test_pr_da_main_cita_os_itens_com_afrouxa_regra` e `test_merge_base_da_main_fora_de_0_e_1_cai_no_nao_li` (2 testes, OK).
- Mutantes, rodados com `forge-mutante --processos 1 tests/mutantes/v048-fechar-rotulos-128.json`: M1 a M7 morreram (`bin/forge-fechar:1673`, `:1674`, `:1676` duas vezes, `:1685`, `:1687`, `:1689`). Na spec realinhada `v048-fechar-pr-main-rotulos.json`, M2 e M3 morreram com `--ids M2,M3` (`:1672`, `:1675`). Cada guarda mudada tem um mutante, e o ramo de falha tem teste de comportamento.
- `shellcheck bin/forge-fechar`: limpo.

## Valor esperado trocado (test_pr_da_main_cita_os_itens_com_afrouxa_regra)
Conferido em `tests/test_fechar_corte.py:503`. Antes, o teste esperava `: #874 #908.`, e com isso os itens #914 (oid `f`*40, que não existe) e #915 (linha sem oid) sumiam como "fora da versão". Rodei `git merge-base --is-ancestor` com esses dois oids: os dois saem com **128** (objeto inválido), e não com 1. O teste antigo afirmava o defeito, porque um erro de leitura virava "fora da versão" sem aviso. O valor novo, `: #874 #908; não li #914 #915 (confira à mão).`, junto com o aviso no stderr, é o comportamento que o E14.554 pede. Os casos que provam a separação continuam no teste: #12 (já na main), que fica fora, e #913 (só na develop, código 1), que fica fora. A troca se justifica e não afrouxa nada.

## Leitura (checklist)
1. Escopo: `na_versao` (`bin/forge-fechar:1670`) separa os códigos: 0 na homolog e 1 na main = da versão; 1 na homolog ou 0 na main = fora; qualquer outro código = não li. A linha vazia é pulada (`:1685`). Antes, a lista vazia virava uma volta com `n` vazio, que só sumia porque o merge-base falhava. O M5 morre pelo subTest da lista vazia.
2. Regras: falha fechada. Leitura que falha não some, vai ao corpo e ao stderr. `R-VERIFY` e `R-FLUXO` não foram tocados.
3. Legibilidade: a função tem o contrato de retorno documentado no comentário (`:1669`). `${achados:+$achados;}` produz `: não li #874 (confira à mão).` quando não há achado, o que o teste novo cobre.
7. Testes: o teste novo passa pelos códigos 0, 1, 2 e 128 no merge-base da main, conferindo o corpo e a presença ou ausência do aviso. Na homolog, o 128 vem do git real (#914/#915).
9. Commits: um só, Conventional Commits em português, com a etapa.
12. Falso de `git`: `GIT_LOG` só intercepta `merge-base --is-ancestor <oid> refs/remotes/origin/main` pela igualdade exata de `$1 $2 $4`, sem prefixo nem substring. O resto vai ao git real.

## Sondas

## Parecer
Aprovado. O item cujo merge-base sai com código fora de 0 e 1 deixa de sumir como fora da versão: vai ao "não li (confira à mão)" no corpo do PR da main, com aviso no stderr. A mensagem diz ao dono o que conferir e onde. O valor trocado no teste existente se justifica, porque ele afirmava o defeito (o 128 foi conferido à mão). As guardas têm mutante morto e o CI do Revisar-sha está verde.
