---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bateria-pareceres-amarela
commit: 113d6e7903145af2651ef9d5f9f7106ca554a73f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (espera amarela da bateria, pareceres; E14.2, volta 2)

Volta 2 (E14.46). Revalidei só o delta `35ea8912..113d6e79` com `forge-check parecer delta`. No domínio está `tests/test_catraca.py`. Fora do domínio estão as três specs de mutante. Li as três mesmo assim, porque guardam um controle. A volta anterior está no git (4843f16d).

## Gatilhos
Gatilhos: controle de merge (catraca, modo `pareceres`), arquivo protegido `tests/catraca.py`.

## Resumo
- A1 (1ª rodada): segue corrigido. `tests/catraca.py` não mudou neste delta.
- A2 (volta 1): **corrigido**. Os `de` estão de novo alinhados à fonte, sem tirar nenhuma guarda.
  - M26 (`v0481-espera-amarela-5.json`) está em `tests/catraca.py:2164`.
  - M27 (mesma spec) está em `:2172`.
  - M1 (`v0481-espera-amarela.json`) está em `:2177`.
  - O `para` de cada um continua abrindo a espera. `ConferirTodas` passou no head. `forge-mutante` no 113d6e790314: M26 a M30 e M1 a M8 das duas specs morreram. As guardas da E47.6 rodam de novo.
- Teste novo `test_reprovado_com_base_trazida_e_comparacao_que_falha_nao_e_espera` (`tests/test_catraca.py:4804`). Ele cobre a 2ª metade da condição de `tests/catraca.py:2138`. Com `arquivos_divergentes` devolvendo None, o veredito é `desatualizado: não comparei` (`bin/forge-check:958`). O teste afirma que a comparação foi tentada e que o resultado não é espera. O mutante M9 (`v048-bateria-pareceres-amarela.json`) tira a frase `mudou depois do parecer` da condição, e morreu. Só o motivo de `bin/forge-check:963` vira espera.
- Teste novo `test_reprovado_de_commit_so_de_parecer_com_sha40_sai_1` (`:4795`). Ele refaz a S1 com o sha40 real do commit que só traz o parecer. Resultado: rc 1, sem `catraca: espera`. O AQ-5 continua sendo defeito.
- O `import unittest.mock` novo só serve ao teste. Nenhum reprovado atual vira espera, e o rc 3 continua sem abrir o merge. Não há problema antigo novo fora do delta, então não abri cartão.

## Parecer
- ci: 113d6e7903145af2651ef9d5f9f7106ca554a73f verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura do delta, `tests.test_catraca.EsperaNaoEVermelho` e `ConferirTodas` no clone de revisão (29 testes, OK) e `forge-mutante` nas três specs tocadas. O delta não traz credencial nem configuração, então não precisei de ferramenta externa. CI do PR #971 no 113d6e79 (run 46179650605): verdes as suítes 3.12 partes 1 a 5 (a 4/5 era a vermelha), `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, a instalação, o teto de pulados e a árvore provada. Quatro checks estão vermelhos só por espera:
- `bateria (pareceres)` e o agregador `bateria`: faltam os pareceres desta volta.
- `catraca`: falta parecer.
- `catraca (conferência)`: R-CONFORMIDADE por `tests/catraca.py`, que pede o rótulo `afrouxa-regra` do dono.
