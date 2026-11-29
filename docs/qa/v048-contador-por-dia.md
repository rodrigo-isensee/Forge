---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-contador-por-dia
commit: 66a1c733892bfbd72d4650300d63fd99fea1191e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 contador --por-dia (E14.287, PR 999, volta 1, delta c7a0e714..66a1c733)

- ci: 66a1c733892bfbd72d4650300d63fd99fea1191e verde

A1 e A2 da 1ª rodada (`tests/test_forge_contador.py`) estão fechados: o bloco `if __name__` foi para o fim (`python3 tests/test_forge_contador.py RitmoPorDia` roda 12 testes, OK) e o teste do fuso afirma `(returncode, stdout)` inteiro, caindo agora por asserção na base.

## Critério → teste → resultado
Obrigação: M2-REGISTRO-RITMO-DIA e as sondas S1 e S2 da segurança (delta); os testes da 1ª rodada seguem passando.
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `--ref` com hífen sai 2 e não chega ao git (S1) | test_ref_que_comeca_com_traco_e_recusada | `--ref=--output=...`, arquivo não criado | passou; cai na base por asserção |
| C0, DEL e C1 do assunto saem `\xNN` e o CR não forja linha (S2) | test_controle_no_assunto_sai_escapado_em_fora | ESC, CR, BEL, DEL, CSI C1 | passou; cai na base por asserção |
| dia pelo fuso da máquina, stdout inteiro (A2) | test_dia_pelo_fuso_da_maquina | virada de dia | passou; cai na base por asserção |

## Cenários e resultado real
Vermelho (`bin/forge-testes --vermelho 62d6f42f1c5d68e539b52269f274d5dc5e821883 --modulos test_forge_contador`), rc 0: `contagem: não prova (passa na base)=36; prova (asserção)=11`. Os três testes novos: `H=ok · B=falha · prova (asserção)`; nenhum cai no HEAD; sem "sem veredito" (o do fuso, antes IndexError, agora prova).

Mutantes (`bin/forge-mutante --base c7a0e7140ca0140be0f87defe1c21e0756c974ba tests/mutantes/v048-contador-por-dia.json tests/mutantes/v048-contador-por-dia-2.json`), rc 0, `base=c7a0e7140ca0140be0f87defe1c21e0756c974ba mb=c7a0e7140ca0140be0f87defe1c21e0756c974ba rev=66a1c733892bfbd72d4650300d63fd99fea1191e`: M1 a M14 `morreu`, sem sobrevivente (M12 a M14 novos, M9 realinhado ao `-z`). Conferi a lista contra o delta: cada guarda nova (hífen na ref, CONTROLE, `-z` com split por NUL) tem mutante.

CI do head: `gh pr checks` do PR 999, head 66a1c733: bateria (passos, pareceres, python 3.14, verificações longas), suíte 1 a 5/5, instalação, teto de pulados, catraca e conferência verdes; suíte não rerrodada localmente.
