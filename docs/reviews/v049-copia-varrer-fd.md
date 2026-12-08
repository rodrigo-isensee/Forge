---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-fd
commit: 11d174c975295054701333fd0057f171a27b8541
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049-copia-varrer-fd (PR 1323, E1.980)

Escopo: E1.976, o A1 recomendado da segurança da release-0.49.3 (rename do `varrer --apagar` pelo caminho). Diff de `02765407..11d174c9`: `bin/forge-copia` (39 linhas de código, dentro do teto H1, um comportamento), testes em `tests/test_forge_copia.py` (classe `VarrerPorFd`, 7 ataques) e 2 linhas de falso em `tests/test_forge_copia_varrer.py`, mutantes em `tests/mutantes/v049-copia-varrer-fd.json` e a âncora reancorada em `tests/mutantes/v049-copia-varrer-apagar-3.json` (AR-12), fragmento em `changelog.d/`.

- ci: 11d174c975295054701333fd0057f171a27b8541 verde

## Achados
- A1 (recomendado) bin/forge-copia:722 · os fds da pasta das cópias e do .lixo abertos por abrir_pasta nunca se fecham em varrer (só no erro do .lixo, linha 595); no CLI o processo sai, mas o teste no processo vaza 2 fds por chamada. Sugestão: try/finally com os.close dos dois no varrer.
- A2 (recomendado) bin/forge-copia:698 · janela residual entre mesma() e conferida(): o git confere por caminho, e a pasta trocada por link logo depois do stat faz conferir outra cópia; o rmtree por fd apaga a movida. Sem ganho de privilégio (a cópia já é gravável no sandbox); fecharia com o git rodando em cwd pelo fd.

## Parecer
Aprovado no head 11d174c9.

O A1 da segurança fica fechado: os três renames de `remover` vão por `src_dir_fd`/`dst_dir_fd` (casa para .lixo, .lixo para casa, .lixo para `fica-`), e nenhum toma caminho; a pasta das cópias e o .lixo abrem com `O_DIRECTORY|O_NOFOLLOW`, o .lixo pelo fd da pasta. Troca por link no meio só move a entrada do link (rename não segue link), e o `rmtree` por fd recusa link, de modo que nada de fora entra na área gravável nem é apagado. Falha fechada: a pasta que não abre dá `(None, None)`, recusa com rc 2 antes de qualquer rename, e o `.lixo` que não abre fecha o fd da casa antes de devolver. Nada afrouxa: a recusa antiga (`.lixo` link) continua, a conferência A5 continua depois do rename, e o caminho só é usado pelo git depois de `mesma()` provar o mesmo inode. A troca do falso de `os.rename` nos 2 testes antigos (pelo nome da cópia em vez do formato das chaves) mantém o que eles afirmam.

Os dois achados são `recomendado` (R-REVIEW): o fd aberto até o fim do processo não abre caminho de ataque, e a janela residual de A2 só causa perda numa cópia que o próprio agente do sandbox já pode apagar.

Provas lidas e rodadas:
- `gh pr checks 1323`: tudo verde no head fora `bateria (espera parecer)`, que espera este parecer.
- `python3 -m unittest tests.test_forge_copia.VarrerPorFd`: `Ran 7 tests ... OK`.
- `bin/forge-mutante tests/mutantes/v049-copia-varrer-fd.json` só com a guarda do inode (bin/forge-copia:698) e a do rename pelo fd (bin/forge-copia:696): os dois morreram. O equivalente declarado (o `except` de `mesma`) tem justificativa coerente: o caminho ilegível também reprova na conferência do git.
