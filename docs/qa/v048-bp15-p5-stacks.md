---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p5-stacks
commit: 31f63e3a654a0d661c14c67d7ddcd2e2677ddaab
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 BP15 P5, seção Entrega nas stacks (E14.1221, PR 1121), revalidação da volta 1

- ci: 31f63e3a654a0d661c14c67d7ddcd2e2677ddaab verde

`gh pr checks 1121` no run do head 31f63e3a (igual ao `gh pr view`): suíte 1 a 10 de 10, teto de pulados, instalação python 3.14, catraca e catraca (conferência), verificações longas, pareceres e passos, todos `pass`; só `bateria (espera parecer)` pendente, que espera o parecer. A suíte inteira não foi rodada aqui.

## Escopo
Primeira rodada (head e59b6164) aprovada com A1 e A2 recomendados. Esta rodada lê só o delta (`forge-check parecer delta`): `changelog.d/v048-bp15-p5-stacks.md`, os dois `pronto.md` e `tests/test_stacks_entrega.py` (agora 19 casos). Sem código de produção.

## Obrigação → teste → resultado

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: negativo de "provedor local" | test_flag_sem_provedor_local_reprova | falta o trecho | coberto |
| A1: "uso" frágil, trocado por `evento` e os 6 campos permitidos | test_uso_sem_campo_permitido_reprova (subTest por campo) | cada campo ausente | coberto |
| A2: exatamente 5 linhas passam | test_no_teto_passa | teto 5 | coberto; teto 5 para 4 faz 2 testes falharem |
| Flag só com valores esperados | test_flag_sem_valores_esperados_reprova | falta o trecho | coberto; tirar o trecho de `LINHAS` faz 1 teste falhar |
| Uso em log próprio | test_uso_pelo_logger_da_stack_reprova | "log próprio" ausente | coberto |
| Uso sem hora do envelope | test_uso_com_hora_do_envelope_reprova | trecho ausente | coberto |
| Uso sem o id da requisição | test_uso_sem_falar_da_requisicao_reprova | trecho ausente | coberto |
| Serviço hospedado citado sem endereço | test_servico_hospedado_sem_endereco_reprova | lista `HOSPEDADOS` | coberto |

## Resultado real
- `python3 -m unittest tests.test_stacks_entrega` no head: 19 testes, OK. Os dois `pronto.md` reais passam o verificador novo (o teste que lê as stacks está entre os 19).
- Mutação manual no verificador: `TETO_LINHAS` 5 para 4 morre (failures=2); remover "valores esperados" de `LINHAS` morre (failures=1).
- Limite: "sem pid nem máquina" e "aviso no log" estão nos `pronto.md` mas não no verificador; fora das obrigações pedidas, sem achado.
- Vermelho: os testes novos exercem o verificador sobre texto sintético; a prova é cada negativo reprovar o seu ramo, o que as mutações acima mostram. Sem spec de mutantes (pedido de conteúdo, sem guarda em `bin/`, `hooks/`, `.githooks/` nem `tests/catraca.py`).
- Declarar seguro é fora do meu domínio (`R-SEGURANCA`).
