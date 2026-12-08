---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-fd
commit: 11d174c975295054701333fd0057f171a27b8541
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1323, E1.982)

Cartão SEG-COPIA-VARRER-RENAME-POR-CAMINHO: correção do A1 recomendado da segurança da release-0.49.3. Veredito no head 11d174c9: **aprovado**; o A1 fica fechado.

## Gatilhos
Gatilhos: arquivo de controle (bin/forge-copia, varrer --apagar), apagar e mover pasta no disco do dono

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido, com evidência:

- **A1 fechado.** `bin/forge-copia:696` renomeia por `src_dir_fd=casa` e `dst_dir_fd=lixo`; `casa` e `.lixo` abrem com `O_DIRECTORY|O_NOFOLLOW` (`bin/forge-copia:587` e `:593`, o `.lixo` relativo ao fd da pasta). A pasta das cópias trocada por link depois da abertura não muda o diretório de origem do rename: nada de fora entra no `.lixo` nem na área gravável. Provas: `VarrerPorFd.test_ataque_1` e `test_ataque_2` (`tests/test_forge_copia.py`), que caem sem a correção; mutantes das guardas de fd em `tests/mutantes/v049-copia-varrer-fd.json`.
- **Volta ao nome** pelos mesmos fds (`bin/forge-copia:705`): a cópia suja volta à pasta de verdade, nunca pelo link (`test_ataque_5`).
- **Falha fechada.** Pasta ou `.lixo` que não abre (link, permissão): `abrir_pasta` devolve `(None, None)` e o `varrer` sai 2 antes de qualquer rename (`bin/forge-copia:594-596`, `:723-724`; `test_ataque_3`, `test_ataque_4`, `test_ataque_6`).
- **Git por caminho só sobre o inode movido.** `mesma` (`bin/forge-copia:671-678`) compara dispositivo e inode do caminho do `.lixo` com a entrada do fd; diferente ou ilegível, a cópia fica. Resta a janela entre o `stat` de `mesma` e o git de `conferida` (`:698-701`): uma segunda troca ali faria o git conferir outra pasta e o `rmtree` pelo fd apagar a cópia movida sem a 2.ª conferência. Quem pode fazê-lo já escreve em `~/.forge-contrib` e apaga a cópia direto: não há ganho de privilégio nem pasta de fora atingida (o `rmtree` vai por `dir_fd=lixo`, `:709`). Sem caminho de ataque, não é achado.
- **fds.** Fechado no ramo de falha (`:595`); no caminho feliz `casa` e `lixo` vivem até o fim do processo, que é curto, e são não herdáveis (padrão da linguagem), então nenhum git filho os recebe. Nada vaza.
- **Nada afrouxa.** O diff só troca o rename por caminho pelo rename por fd e acrescenta a recusa; a trava, a sombra, a lista positiva e a dupla conferência seguem iguais. Os dois testes alterados em `tests/test_forge_copia_varrer.py:368` e `:640` passaram a reconhecer o rename pelo nome da origem, sem perder o ataque que exercitam. O mutante reancorado em `tests/mutantes/v049-copia-varrer-apagar-3.json` mantém a guarda do `--seco` sem criar o `.lixo`. O mutante marcado equivalente em `mesma` tem justificativa coerente (caminho ilegível reprova na conferência do git).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados localmente, um por vez: `tests.test_forge_copia.VarrerPorFd` (7 OK) e `tests.test_forge_copia_varrer.Apagar` (24 OK). Suíte inteira e mutação: CI do head 11d174c9 verde (suíte 1 a 10, instalação, catraca), com só o check que espera este parecer pendente. Ferramentas ausentes no ambiente (lacuna): gitleaks, semgrep, zizmor, actionlint, osv-scanner; o delta não toca dependência nem workflow.
