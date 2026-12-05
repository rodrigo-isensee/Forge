---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-rerun-tentativa
commit: 05079fcf7f3c8bc9699f1466dbe70ff7a97c06f8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1211, E1.390)

Gatilhos: workflow do CI, controle do Forge (catraca, check exigido do merge).

Lido: o diff do head `05079fcf` contra a base `9329ef08` (`.github/workflows/catraca.yml`, `tests/test_catraca_rotulo_nao_cancela.py`, `tests/mutantes/v049-catraca-rerun-tentativa.json`, fragmento do changelog) e o `catraca.yml` inteiro.

- ci: 05079fcf7f3c8bc9699f1466dbe70ff7a97c06f8 verde
Detalhe: `gh pr checks 1211`, runs 47494985019 e 47494985012 no head `05079fcf`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)` (arquivo protegido, falta o rótulo do dono).

## O ataque e o conserto
- **Rerun só do agregador: cai.** Ao reexecutar só o job `catraca`, o GitHub reaproveita o `result` e as saídas da conferência da tentativa anterior, e a guarda de rodada mais nova (`catraca.yml:78-91`) não roda. A conferência agora exporta a própria tentativa (`catraca.yml:43`), e o agregador a compara com a dele (`:107-108`, `:113`). Tentativa 2 contra conferência da 1: rc 1. Teste: `test_tentativa_2_com_a_conferencia_da_1_sai_vermelha`.
- **Reexecução da rodada inteira: segue possível.** A conferência roda de novo e exporta o mesmo número. Teste: `test_tentativa_2_com_a_conferencia_da_2_passa`. Uma rodada antiga reexecutada inteira continua barrada pela guarda de rodada mais nova (mesmo `run_id`, existe run com id maior).
- **Conferência vermelha, cancelada ou pulada: segue vermelha** (`:111`). Teste: `test_primeira_tentativa_passa_e_conferencia_vermelha_segue_vermelha`.
- **A saída existe de fato no runner.** O agregador passou na tentativa 1 do run 47494985012. Se a saída viesse vazia, a comparação com `1` teria reprovado.

## Caminho novo e afrouxamento
Afrouxa: não. O conserto só acrescenta uma condição de reprovação. A anterior (`[ "$CONFERENCIA" = success ]`) segue igual, agora com `|| exit 1` explícito, que não depende do `bash -e` do runner.

Não há token, permissão nem gatilho novos. O agregador segue com `permissions: {}` (`:100`), e o teste cobre isso. A conferência mantém as mesmas permissões de leitura (`:35-39`), e os eventos (`:7-8`) não mudaram. Os dois valores comparados vêm de `github.run_attempt`, um inteiro posto pelo GitHub, e entram por `env:`, sem interpolação no script. Por isso não há injeção.

Sondas locais no passo do agregador:
- saída vazia contra 1: rc 1;
- 1 contra tentativa vazia: rc 1;
- `1 ` com espaço: rc 1;
- 3 contra 2: rc 1;
- vazio contra vazio: rc 0, mas não explorável, porque `github.run_attempt` do próprio agregador nunca vem vazio no runner.

O mutante de `tests/mutantes/v049-catraca-rerun-tentativa.json` cobre a igualdade (`:113`) e a saída (`:43`).

Resíduo, já declarado no PR e fora deste conserto: um texto do PR mudado sem disparar rodada nova (edição por outro workflow com o token padrão) não é coberto. Esse workflow não existe hoje.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei `python3 -m unittest tests.test_catraca_rotulo_nao_cancela`: `Ran 15 tests ... OK`. A suíte inteira vale pelo CI do head. Não rodei mutante (restrição da noite). Faltam no PATH as ferramentas de varredura de workflow e de segredos, e eu não as instalo; por isso a revisão do workflow foi estática, à mão.
