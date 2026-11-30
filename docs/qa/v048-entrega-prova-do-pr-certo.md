---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-prova-do-pr-certo
commit: 42dc130ef100df5ed4624b03f88b24b85619942d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 entrega confere que a prova é do PR certo (E14.728, PR 1063, classe C, E14.779, revalidação da volta 1)

Delta `5c1bbefe..42dc130e` (a 1ª rodada avaliou 5c1bbefe): `bin/forge-check` (`specs_da_branch`, `motivo_da_mutacao`), `tests/test_meta85_entrega.py`, specs de mutante, `pronto.md` de python e node-react. 1ª rodada: reprovado (A1 bloqueante, A2 recomendado).

- suíte: 42dc130ef100df5ed4624b03f88b24b85619942d rc=0 módulos=test_meta85_entrega
- ci: 42dc130ef100df5ed4624b03f88b24b85619942d verde
- ci: pendente na leitura (`gh pr checks 1063`: bateria passos, python 3.14, verificações longas, pareceres, instalação e a parte 5/5 verdes; partes 1 a 4 da suíte e "espera em andamento (CI)" em andamento). Sem `ci: <sha40> verde` ainda; o merge exige o CI do head todo verde.

## Revalidação dos achados
| Achado | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: volta lê as specs de `base_sha...head` | `test_volta_le_as_specs_da_branch_inteira` (S1), `test_volta_sem_a_linha_do_mutante_reprova` (S2) | spec fora do delta do `--desde` | resolvido |
| A2: `spec=<sha256>` conferido contra os blobs | `test_outra_spec_do_mesmo_pedido_sem_rodada_reprova`, `test_so_a_spec_alheia_tocada_reprova`, `test_spec_rodada_em_outra_versao_reprova`, `test_todas_as_specs_da_branch_rodadas_em_duas_linhas_passam` | spec sem rodada, versão antiga, spec alheia, duas chamadas | resolvido |
| A2: `só os ids:` recusado | `test_rodada_parcial_por_ids_reprova` | rodada parcial | resolvido |

O `spec=` do log vem de `bin/forge-mutante:1041` (sha256 dos bytes da spec) e o forge-check hasheia os mesmos bytes do blob no head: o formato casa. S1 e S2 agora são testes do PR. A frase nova dos `pronto.md` (python e node-react) é igual nas duas stacks e descreve o que a ferramenta exige.

## Execução
- `python3 -m unittest tests.test_meta85_entrega` · Ran 29 tests, OK.
- `bin/forge-testes --vermelho 13842607 --modulos test_meta85_entrega` · prova (asserção)=6 (os dois da volta e quatro da A2 que reprovam), não prova=23 (positivos e anteriores, por desenho); nenhum cai no HEAD.
- `bin/forge-mutante tests/mutantes/v048-entrega-prova-do-pr-certo.json tests/mutantes/v048-entrega-prova-do-pr-certo-2.json --processos 3` · rev=42dc130ef100; EP-M1 a EP-M8 e EP2-M1 a EP2-M4 morreu.
- `bin/forge-mutante tests/mutantes/v0479-meta85-forge-check.json` · M5 a M8 morreu na saída vista (M1 a M4 cortados da saída; M4 só teve o argumento renomeado).
- `bin/forge-mutante --cobertura --base 5c1bbefe…`: condições novas (3837, 3839, 3847) cobertas por EP-M4, EP2-M2, EP2-M3 e EP2-M4; "spec editada" só nas duas specs que acompanham a renomeação `pedidos` para `specs`, sem afrouxamento. Isenção do `or ()` (3783) aceita: o mesmo diff já rodou em `linhas_de_entrega` e a falha do git reprova lá (`falhas`); nenhum teste provoca falha só na 2.ª leitura.

## Não coberto
Acessibilidade e E2E: n/a (controle de linha de comando). Forja deliberada do log: fora do alcance, a defesa é o revisor rodar a mutação no head.
