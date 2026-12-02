---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: 7731ecc2efe588d30521d47ade3f782da854dcd0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1399, entrega do E14.1395, Catraca sem cancelamento por concorrência)

Diff lido: `351dd093..7731ecc2`, com `.github/workflows/catraca.yml`, os dois testes, o mutante e o fragmento do changelog. O PR ainda não existe, então não há CI para citar. Rodei o PQ-1 do autor (`tests.test_catraca_limpeza_nao_cancela` e `tests.test_catraca_rotulo_nao_cancela`): 16 testes, OK. O teste falha sem o conserto. Com o `catraca.yml` da base, 12 falhas. Com o mutante M1 (`cancel-in-progress: true`), `test_concorrencia_da_catraca_nao_cancela_em_andamento` falha.

## Gatilhos
Gatilhos: workflow de CI, check exigido da conformidade (catraca, rótulo do dono, ADR 0008)

## Achados
- A1 (recomendado) .github/workflows/catraca.yml:23 · sem cancelar, a rodada velha (rótulo lido antes da revogação, ou corpo velho) fecha `catraca` verde e esse verde vale até a conferência da rodada nova acabar; antes, o unlabeled/edited a cancelava (vermelho). Janela de merge fora do forge-fechar.

## Sondas

## Detalhe dos achados
**O que não afrouxa.** O grupo continua único por PR (`:22`), então as rodadas correm em série e a última a terminar é a do evento mais novo. O agregador segue com `always()` (`:82`) e só aprova com a conferência em success. A espera (`:66-67`) continua recusando um `catraca` verde anterior no head. A Obsoletas continua listando só runs do `ci.yml`. O push (`synchronize`) muda o head, e o verde velho fica no sha antigo, então não vale para o novo. Nenhum outro workflow cancela runs.

**A1, janela transitória do verde velho.** Evidência: `.github/workflows/catraca.yml:23`. O job do agregador só nasce quando a conferência termina. No run 46908902205, o agregador foi criado às 14:59:13, no instante em que a conferência fechou. No 46909002424, foi criado às 15:00:31, e a conferência fechou às 15:00:29. Caminho de ataque:
1. A rodada L (de `labeled`, ou de um push com corpo válido) lê o rótulo ao vivo e depois o dono revoga o rótulo, ou o corpo é editado para algo que reprova o T1.
2. Agora L não é mais cancelada: termina com `catraca` success.
3. A rodada U, do evento novo, fica pendente sem job. Depois roda a conferência, que leva de 45 s a 10 min, e só então cria o seu `catraca`.
4. Nesse intervalo, o último `catraca` do head é o verde velho, e `catraca` é o check exigido da develop (regra da branch lida: `bateria`, `bateria (python 3.14)`, `catraca`). Quem tem escrita pode mesclar pela interface ou por `gh pr merge` direto, contornando a revogação do dono (ADR 0008).

Antes deste PR, o `unlabeled`/`edited` cancelava L e o agregador dela saía `failure`. Mitigação existente: o `forge-fechar` exige todo check-run do head verde, e o `catraca (conferência)` de U nasce `queued` logo no início da rodada. Ele também relê o rótulo antes do merge. Por isso o caminho da fábrica está guardado, e sobra só o merge manual dentro da janela.

Severidade: baixa (um ator com escrita, numa janela de minutos, contra uma revogação recente). Correção mínima: no fim da conferência, um passo com `!cancelled()` (o job já tem `actions: read`) lista pela API as runs do `catraca.yml` com `head_sha` igual a `HEAD_SHA` e sai 1 se houver run com id maior que `github.run_id`. Assim a rodada obsoleta sai vermelha e a nova decide. Isso não traz de volta o vermelho preso do #1136: se a nova produzir `catraca`, ela o substitui; se cair na espera, o vermelho está certo (falta o rótulo), e a espera já aceita `failure` como o último. Sobra uma janela de segundos entre essa leitura e o fim do agregador. Esforço: P. Dono: `devops-engineer` (workflow; envio pelo dono do token com escopo `workflow`).

**Ajuste em `tests/test_catraca_rotulo_nao_cancela.py` (pedido no brief).** O ajuste é o mínimo. Só mudam as asserções que o modelo novo inverte:
- `test_os_demais_eventos_cancelam_a_obsoleta` vira `test_nenhum_evento_cancela_a_rodada`, agora sobre `TODAS`.
- As tuplas esperadas de `test_o_evento_mais_novo_do_rotulo_decide`, `test_revogacao_ou_edicao_depois_do_rotulo_vence` e `test_push_com_rotulo_valido_nao_sobrevive_a_revogacao` foram atualizadas.

Seguem intactos o grupo único, o `labeled` sem cancelar e `test_o_ultimo_evento_sempre_e_a_rodada_que_decide` (todas as combinações de 3 eventos). Nenhuma asserção do grupo único foi removida. O docstring do módulo (`:1-3`) ainda descreve o modelo antigo. Isso é estilo e vai ao `tech-lead`, não é achado de segurança. Esses testes modelam a fila e não a janela do A1. Se o A1 for corrigido, entra com teste próprio.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. O cartão da rodada anterior sobre a nova tentativa manual com payload velho (`docs/security/v048-rotulo-nao-cancela-catraca.md`) segue em aberto, fora deste delta. Ferramentas: leitura estática, o PQ-1, a troca pelo workflow da base, o mutante M1 e a leitura pela API dos jobs dos runs 46908902205 e 46909002424 e dos check-runs do head af72ae81. Faltaram no ambiente o linter de workflow, o analisador de segurança de workflow e o varredor de segredos (lacuna, sem instalação; R-CUSTO).
