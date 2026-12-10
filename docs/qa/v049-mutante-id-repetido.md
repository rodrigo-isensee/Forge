---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-id-repetido
commit: a034beab9fa51a05785643c90749d508507ff5d4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049-mutante-id-repetido (PR 1303, E1.885), head a034beab

- ci: a034beab9fa51a05785643c90749d508507ff5d4 verde

`gh pr checks 1303` no head a034beab: tudo verde (suíte 1/10 a 10/10, instalação, catraca, árvore já provada); só `bateria (espera parecer)` pendente, que espera este parecer (R-QA). Cópia própria criada com `forge-copia clone ... --revisao`, `FORGE_SUITE_PROCS=1`, só o que o diff toca, um por vez.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `--conferir --todas` acusa id repetido entre specs do pedido, rc 1 | ConferirIdRepetido.test_ataque_1 | repetição entre duas specs | passou (cai na base 8ab7c6e9) |
| `--conferir --base` acusa a spec do diff contra spec do rev fora do diff | test_ataque_2 | spec fora do diff entra só na comparação | passou (cai na base) |
| Árvore sem `--rev` lê a árvore; com `--rev`, o commit | test_base_na_arvore_acusa..., test_base_compara_com_a_arvore... | spec nova sem commit | passou (caem na base) |
| Spec dividida (`-2`) é o mesmo pedido | test_spec_dividida_conta_como_o_mesmo_pedido | sufixo do nome | passou (cai na base) |
| Pedidos diferentes não acusam | test_ataque_3 | pedido distinto | passou |
| A caixa diferencia | test_ataque_4 | `m1` x `M1` | passou |
| Spec inválida segue rc 2 | test_ataque_5 | spec inválida | passou |
| Sem repetição a saída fica igual | test_ataque_6 | saída inalterada | passou |
| Spec fora do diff inválida ou ilegível só sai da comparação | test_spec_fora_do_diff_invalida_so_sai_da_comparacao | JSON quebrado, chave faltando | passou |

## Vermelho antes do verde (R-QA)
`TMPDIR=$(mktemp -d) bin/forge-testes --vermelho 8ab7c6e9 --modulos test_forge_mutante`, rc=0:
`vermelho: base=8ab7c6e91094 head=a034beab9fa5 módulos=test_forge_mutante (restrito por --modulos)`; `contagem: não prova (passa na base)=183; prova (asserção)=6`. Dos 10 da classe, 5 provam (ataques 1 e 2, os dois da árvore/commit e a spec dividida); os 5 que passam na base são guardas de não regressão (pedidos diferentes, caixa, inválida, saída igual, fora do diff inválida), cada um morto por mutante abaixo ou borda declarada. Rodada direta da classe: `Ran 10 tests ... OK`.

## Mutação
`bin/forge-mutante tests/mutantes/v049-mutante-id-repetido.json`, rc=0, todos morreram, nenhum sobrevivente:
`morreu · bin/forge-mutante:917`, `:915`, `:954`, `:955`, `:925` (as cinco guardas da spec). Conferi a lista contra o diff: as cinco condições novas de `ids_repetidos` e da chamada em `conferir` têm mutante.

## Riscos ditos no PR, conferidos
- `--conferir --todas` na cópia: 1190 linhas `id de mutante repetido` (dívida antiga, confere com o PR) e 26 outras, rc 1.
- `--conferir --base 8ab7c6e9 --rev HEAD`: rc 0, 4,6 s (o PR diz cerca de 5 s). Custo aceito.

## tests/test_forge_abrir_pr.py (+4 -3, fora dos arquivos do brief)
Efeito necessário: `forge-abrir-pr` chama `--conferir --base`, e `ArquivosDoBrief.commitar` copiava a mesma spec com o id igual, o que agora dá rc 1. Cada cópia ganha id próprio; só muda o id, as afirmações dos testes ficam intactas e nenhum teste some ou é pulado. `python3 -m unittest tests.test_forge_abrir_pr.ArquivosDoBrief`: `Ran 8 tests ... OK`.
