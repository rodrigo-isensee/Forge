---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr
commit: 2cffc7e583f484f4ae4ffcff1d37cac9730c320a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (O2-ABRIR-PR-UNICO, PR1), revalidação das voltas 1 e 2 (E14.199)

Gatilhos: controle do Forge (portão local antes do PR), execução de comando externo (gh) com entrada do chamador.

Delta lido (`forge-check parecer delta`, d0727d1b..2cffc7e5): no domínio, só `bin/forge-abrir-pr` (volta 1); fora, `tests/test_forge_abrir_pr.py` e as specs `tests/mutantes/v048-abrir-pr*.json`. A volta 2 (2cffc7e5) só toca o teste: o bare do `setUp` passa por `remoto_sem_manutencao` (`tests/test_forge_abrir_pr.py:41`), que grava a config só no repositório temporário, sem as `GIT_*` herdadas (`tests/ambiente_git.py:50-58`); sem efeito de segurança.

Achados anteriores:
- A1 (bloqueante): corrigido. `--corpo -` recusado com saída 2 (`bin/forge-abrir-pr:71-72`); o gh recebe pelo stdin o texto já lido e conferido (`:107-108`, `--body-file -` com `input=corpo`), sem reler arquivo. Testes: `test_de_subpasta_o_gh_recebe_o_corpo_conferido` (S1) e `test_corpo_traco_e_recusado_sem_gh` (S2).
- A2 (recomendado): corrigido. `conferir_remoto` (`:54-61`) lê `ls-remote origin refs/heads/<ramo>`, casa o nome inteiro e exige o hash igual ao HEAD, senão falta e saída 1 sem gh (`:102`). Teste: `test_remoto_diferente_do_head_sai_1_sem_gh`.
- Conferido também no delta: fora de repositório sai 2 antes de qualquer outro git (`:87-89`, `test_fora_de_repositorio_sai_2_sem_gh`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head 2cffc7e5 (PR #987): `gh pr checks` com rc 0, suíte 1 a 5, bateria, catraca e instalação verdes. Na cópia de revisão rodei `tests.test_forge_abrir_pr` e `tests.test_ambiente_git`: 31 testes OK. Ferramentas: só leitura local; nenhuma varredura externa.
