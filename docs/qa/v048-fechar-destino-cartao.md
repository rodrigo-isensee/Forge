---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-destino-cartao
commit: 2938e116ed272f022547e76bd611fe3cbed556b2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: forge-fechar --cartao-para (PR 1080, 1ª rodada)

- ci: 2938e116ed272f022547e76bd611fe3cbed556b2 verde

`gh pr checks 1080` no head: todos os checks concluídos verdes (suíte 1/5 a 5/5, instalação, python 3.14, verificações longas, catraca, pareceres, passos, teto de pulados); fica pendente só `bateria (espera parecer)`, que espera este parecer.

## Critério → teste → resultado
Pedido de controle (guarda de `bin/forge-fechar`); sem `CA-n` de UX, a obrigação é QUADRO-ATUALIZADO-PELO-MERGE.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| cartão vai ao destino dado depois do merge | test_cartao_para_aguardando_move_o_cartao_para_la_depois_do_merge | ordem merge → movimento | passou; mutante M5 morreu |
| cartão do corpo do PR segue o destino | test_cartao_do_corpo_segue_o_destino_dado | AE2 | passou |
| já no destino não grava | test_cartao_ja_no_destino_nao_grava | idempotência | passou; M1 morreu |
| já em Pronto não volta | test_cartao_ja_em_pronto_nao_volta_para_aguardando | o merge não devolve cartão | passou; M2 morreu |
| destino fora da lista (vazio, minúscula, outra coluna) para antes do passo 1 | test_cartao_para_fora_da_lista_para_antes_do_passo_1 | valor inválido, vazio | passou; M3 morreu |
| flag sem valor | test_cartao_para_sem_valor_para_antes_do_passo_1 | argumento ausente | passou; M4 morreu |
| movimento que falha imprime o destino com escape | test_movimento_para_aguardando_que_falha_imprime_o_destino | espaços e acento no comando | passou |
| dry-run descreve o destino | test_dry_run_descreve_o_destino_dado | sem gravar | passou |
| padrão segue Pronto | testes antigos do módulo (verdes na base e no head) | regressão | passou |

## Conferência da lista de mutantes contra o diff
Linhas de guarda mudadas em `bin/forge-fechar`: a condição do já-no-destino (M1, M2), o `case` de validação (M3), o `shift 2 || die` (M4), o `--para "$para_cartao"` do movimento (M5). O aviso de falha e as linhas de dry-run mudaram só a impressão e têm teste (falha e dry-run) acima; nenhuma condição sem mutante. `forge-mutante --cobertura` só lê Python e respondeu `não coberto: bin/forge-fechar` (arquivo shell); a conferência acima foi à mão.

## Execução
Mutantes (`bin/forge-mutante tests/mutantes/v048-fechar-destino-cartao.json`), rev=2938e116ed27:
```
M1 · morreu · bin/forge-fechar:1082
M2 · morreu · bin/forge-fechar:1082
M3 · morreu · bin/forge-fechar:243
M4 · morreu · bin/forge-fechar:150
M5 · morreu · bin/forge-fechar:1083
```
C3 do v046 atualizado (`bin/forge-mutante tests/mutantes/v046-fechar-lote.json`): C1 a C8 todos `morreu` (C3 · morreu · bin/forge-fechar:1082).

Vermelho antes do verde (`bin/forge-testes --vermelho e83f64032cd9abe99dbdc84648a92a3b41ecf99a --modulos tests.test_fechar_move_cartao`):
```
vermelho: base=e83f64032cd9 head=2938e116ed27 módulos=test_fechar_move_cartao (restrito por --modulos)
contagem: não prova (passa na base)=20; prova (asserção)=8
```
Os 8 testes novos caem na base e passam no head; os 20 "não provam" são os preexistentes. Módulo no head: `python3 -m unittest tests.test_fechar_move_cartao` · 28 testes OK.
