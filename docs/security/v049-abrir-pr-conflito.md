---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-conflito
commit: 0d41da0ac3fc97781f9149b4307f94e2f866898e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049-abrir-pr-conflito (E1.900, volta 1)

Gatilhos: controle que analisa saída do git (catraca de abertura de PR), nome de arquivo vindo da branch exibido ao operador.

Delta lido (`forge-check parecer delta`): `099c8560..0d41da0a`; no domínio só `bin/forge-abrir-pr`. A rodada anterior (reprovado em `099c8560`) fica no git.

Estado dos achados anteriores:
- A1 (bloqueante) fechado: `CONTROLE` agora cobre `\x7f-\x9f` (`bin/forge-abrir-pr:53`), e `sem_controle` (`:101-103`) troca C1 por `?`; aplicado a cada nome em `:117`.
- A2 (recomendado) fechado: `unicodedata.category(c) == "Cf"` vira `?` no mesmo `sem_controle`.
- Sonda S1 virou teste: `test_nome_com_c1_e_formato_invisivel_sai_sem_eles` (U+009B e U+202E ausentes do stdout, `a?31mB?C` na falta, nenhuma chamada ao `gh`).

O delta não abre furo novo: só muda o saneamento do texto exibido; o caminho de decisão (rc do merge-tree, OID no 1.º campo, falha fechada) e o `--end-of-options` (agora com teste por git falso, `test_merge_tree_recebe_end_of_options_antes_da_base_e_do_head`) seguem como conferidos na rodada anterior.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado: `tests.test_forge_abrir_pr.ConflitoComABase` (8 testes, OK, `FORGE_SUITE_PROCS=1`). CI do head `0d41da0a`: suíte (partes 1 a 10), baterias, instalação e catraca verdes; só `bateria (espera parecer)` pendente, que depende deste parecer.
