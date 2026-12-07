---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissa-caixa
commit: 157eed309c1a962fd60cb1d1a73b3c31f0eb3221
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 pergunta aberta casa a etapa sem caixa e só avisa com afrouxa-regra no literal (E1.857, PR 1295, volta 1)

Escopo: delta `ae5dba10..157eed30` (`forge-check parecer delta`): `bin/forge-check` (AFROUXA_REGRA_NO_LITERAL, `premissa_da_pergunta_aberta`), 7 testes novos em `SelarPerguntaAberta`, spec de mutantes e changelog. Obrigação: E1.832, A1 (comum aos 3 pareceres) e A2 (review e QA) da rodada anterior.

- ci: 157eed309c1a962fd60cb1d1a73b3c31f0eb3221 verde

`gh pr checks 1295` no head: suíte partes 1 a 10, bateria (passos, python 3.14, verificações longas, pareceres), instalação, teto de pulados e catraca (conferência) verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam parecer e rótulo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: "rótulo" de negócio reprova | test_afrouxa_regra_de_negocio_com_rotulo_reprova, test_afrouxa_regra_rotulo_do_campo_opcional_reprova | palavra solta no literal | passou; vermelho na base |
| A1: rótulo só no contexto reprova | test_afrouxa_regra_com_rotulo_so_no_contexto_reprova | fora do literal | passou; vermelho na base |
| A1: guarda com "rótulo de exceção" reprova | test_afrouxa_regra_de_guarda_com_rotulo_de_excecao_reprova, test_afrouxa_regra_guarda_antes_e_rotulo_depois_reprova | rótulo sem a palavra | passou; vermelho na base |
| A2: palavra no literal basta, sem "rótulo" | test_afrouxa_regra_no_literal_sem_o_rotulo_so_avisa | aviso rc=0 | passou; vermelho na base |
| pergunta sem literal reprova | test_afrouxa_regra_sem_literal_reprova | tipo no prefixo não conta | passou (guarda de regressão: passa na base por outro caminho) |

## Vermelho antes do verde
`bin/forge-testes --vermelho ae5dba10 --modulos test_selo_e_entrega` (rc=0):
```
vermelho: base=ae5dba102744 head=157eed309c1a módulos=test_selo_e_entrega (restrito por --modulos)
6 testes novos · H=ok · B=falha · prova (asserção): afrouxa_regra_com_rotulo_so_no_contexto, _de_guarda_com_rotulo_de_excecao, _de_negocio_com_rotulo, _guarda_antes_e_rotulo_depois, _no_literal_sem_o_rotulo_so_avisa, _rotulo_do_campo_opcional
contagem: não prova (passa na base)=229; prova (asserção)=6
```
Nenhum teste cai no head. `python3 -m unittest tests.test_selo_e_entrega.SelarPerguntaAberta`: 12 testes, OK.

## Mutação
`bin/forge-mutante tests/mutantes/v049-selar-premissa-aberta.json --base ae5dba10` (rc=0), linha `base=ae5dba1027447dacaac67e324babf4b76938a042`: SPA-M1 a SPA-M10, 10 de 10 morreram (linhas 10419 a 10430). `--cobertura --base ae5dba10`: 10426 e 10427 cobertas por SPA-M10, SPA-M4 e SPA-M5; nenhuma guarda sem mutante.

## Parecer
Aprovado no head 157eed30. O literal da pergunta é a única fonte do aviso: a palavra afrouxa-regra inteira (sem hífen ou letra colada) avisa; rótulo solto, tipo no prefixo e pergunta sem literal reprovam. A1 e A2 da rodada anterior fechados; nada novo no delta.
