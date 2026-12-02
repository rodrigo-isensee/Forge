---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: 7731ecc2efe588d30521d47ade3f782da854dcd0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 · LIMPEZA-CANCELA-CATRACA (E14.1397, entrega do E14.1395)

Diff `351dd0939..7731ecc2` (Base-sha do brief): `.github/workflows/catraca.yml` (1 linha de código, comentário reescrito), `tests/test_catraca_limpeza_nao_cancela.py` (novo), `tests/test_catraca_rotulo_nao_cancela.py` (ajuste), `tests/mutantes/v048-limpeza-nao-cancela-catraca.json`, fragmento em `changelog.d/`. Um comportamento, bem abaixo do teto H1.

## Achados
- A1 (recomendado) .github/workflows/catraca.yml:23 · Em série, após `labeled` com rodada em andamento, um `unlabeled` só reavalia depois que ela termina: o verde velho do head vale até a rodada nova criar o job `catraca`. A janela já existia sem rodada em andamento; agora cresce até o teto do job. Medir em cartão.

## Sondas

## Parecer
**Aprovado.**

- **Faz o que o cartão pede.** O cartão (ordem do dono de 02/12 11:58) aceita "nenhuma limpeza cancela a catraca, ou a checagem considera só a última rodada". A causa achada (a concorrência da própria Catraca, `cancel-in-progress` verdadeiro para todo evento fora do `labeled`) bate com o histórico de 12:05; `cancel-in-progress: false` com o grupo único `catraca-${{ github.ref }}` elimina o cancelamento da rodada em andamento, e a Obsoletas segue listando só o `ci.yml` (M2 o guarda).
- **Nada na Catraca afrouxa no conteúdo.** O grupo segue único por PR (sem rodadas paralelas, a velha não decide depois da nova); os gatilhos são os mesmos; o agregador `catraca` segue com `if: always()` e só passa com a conferência em `success`; o passo `espera` (último `catraca` do head) não mudou e fica mais confiável em série. A revogação do rótulo ainda vence: a rodada do `unlabeled` corre por último e lê os eventos do rótulo pela API (`tests/catraca.py:1665`). A única diferença de tempo está em A1 (recomendado: janela que já existia, sem defeito provado).
- **O teste falha sem o conserto.** Com a linha antiga (`${{ github.event.action != 'labeled' }}`) posta à mão na cópia do revisor e restaurada depois: 11 falhas em 16 (`test_concorrencia_da_catraca_nao_cancela_em_andamento`, `test_nenhum_evento_cancela_a_rodada` em 5 ações, `test_o_evento_mais_novo_do_rotulo_decide`, `test_push_com_rotulo_valido_nao_sobrevive_a_revogacao`, `test_revogacao_ou_edicao_depois_do_rotulo_vence` em 3). `bin/forge-mutante tests/mutantes/v048-limpeza-nao-cancela-catraca.json --processos 1`: `M1 · morreu · .github/workflows/catraca.yml:23`, `M2 · morreu · .github/workflows/obsoletas.yml:49`. `--cobertura --base 351dd093`: `não coberto: .github/workflows/catraca.yml` é o aviso por arquivo de tudo o que não é Python; a única guarda mudada (linha 23) tem M1.
- **Ajuste em `tests/test_catraca_rotulo_nao_cancela.py` é o mínimo.** Só mudam as asserções que descreviam o modelo antigo (o evento fora do `labeled` cancelava a em andamento): `test_os_demais_eventos_cancelam_a_obsoleta` vira `test_nenhum_evento_cancela_a_rodada` (o nome antigo afirmaria o contrário) e três testes trocam o esperado de "cancelada, a nova em andamento" para "em andamento termina, a nova pendente". O simulador, `test_o_ultimo_evento_sempre_e_a_rodada_que_decide` (todas as sequências de 3 eventos), o grupo por PR, os gatilhos e o agregador ficam intactos e verdes. A docstring do módulo (linhas 1 a 3) ainda descreve o modelo antigo; fica para o autor na volta, se houver, sem bloquear.
- **Catraca local** (`python3 tests/catraca.py --base 351dd093`, rc=1): `catraca.yml` é arquivo protegido e o teste renomeado conta como apagado; os dois pedem o rótulo `afrouxa-regra` do dono (ADR 0008), então o título do PR declara `[afrouxa-regra: ...]` com o motivo. É o caminho previsto, não afrouxamento de conteúdo; os três "valor esperado trocado" são os conferidos acima.
- **Suíte:** sem PR aberto, sem linha de CI; PQ-1 do autor reproduzido (`python3 -m unittest tests.test_catraca_limpeza_nao_cancela tests.test_catraca_rotulo_nao_cancela`: 16 testes, OK). A suíte inteira fica para o CI do PR.
- **Commit:** `fix(catraca): ...` em Conventional Commits, um commit coerente. Fragmento de changelog presente.
