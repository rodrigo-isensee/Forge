---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-config-neutra
commit: eeb3ed2d7d35d74659a9e22b822266fc0ffaa9b6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049, git_lido com config neutra (PR #1283, E1.731)

A instância que revisa não é a autora (E1.721). Li o diff `17c9e53d..1c0b1928` (2 commits: a sonda `e0db6bbd` e o conserto), os chamadores do `git_lido` (`repositorio_do_remoto`, `tem_commit`, `lista_fechada`) e os dois usos de `lista_fechada` no `bin/forge-check` (2365 e 4719).

`gh pr checks 1283` na 1.ª rodada: os runs 47607284792 e 47607284803 têm `headSha` 1c0b1928 e todos os jobs passaram, `instalação (python 3.14)` (e2e) incluso, junto das 10 partes da suíte e de `catraca (conferência)`. O rc 8 vem só de `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam os pareceres e o rótulo. Os `skipping` são os jobs de push na develop.

## O que foi conferido
1. **Escopo.** Faz o que o cartão GIT-LIDO-CONFIG-GLOBAL pede, nada além: `GIT_CONFIG_GLOBAL=os.devnull` e `GIT_CONFIG_NOSYSTEM=1` no ambiente do `git_lido`, e a docstring atualizada. O `git_sem_filtros` do forge-check fica fora, como o brief do autor manda.
2. **Desenho.** A config fica fora por variável de ambiente, e não por `-c`, o que é o certo: `-c` não anula as entradas `insteadOf` já lidas da global, e as duas variáveis cortam a leitura na origem. O `-c` de `SEM_CONFIG_DA_COPIA` continua valendo, porque a linha de comando é lida depois das variáveis. A config local da cópia segue lida, como antes (a cópia é o objeto da leitura).
3. **O que o git_lido perde da config do usuário.** Pela documentação do git, `safe.directory` só vale na config de sistema, na global e na linha de comando. O `credential.helper` (aqui, `gh auth git-credential` na global) também sai. As consequências estão em A1 e A2 da 1.ª rodada, resolvidos na revalidação abaixo.
4. **Tamanho (H1).** 3 linhas de código em `bin/forge_pareceres.py` (mais 2 de docstring), bem abaixo de 150, e um comportamento só.
5. **Testes.** `GitLidoConfigNeutra` traz um teste por variável. O ataque `insteadOf` vai num `$HOME/.gitconfig` temporário e num `GIT_CONFIG_SYSTEM` exportado por um `git` falso no PATH, que só repassa ao git real e não imita regra nenhuma (checklist 12). O ambiente é zerado com `mock.patch.dict(..., clear=True)` só com PATH e HOME (AR-4). Os dois testes chamam o caminho real, `repositorio_do_remoto`, e checam o comportamento, sem ler a fonte.
6. **Desvio do arquivo de teste.** O brief do autor *sugeria* `tests/test_git_lido_config_neutra.py`. O autor pôs a classe em `tests/test_forge_pareceres.py`, o arquivo que já testa o módulo, para não mexer no mapa do `bin/forge-testes` (ALTERA_O_MAPA). Aceito.
7. **Guardas e mutantes.** As linhas 322 e 323 trazem um mutante cada, em `tests/mutantes/v049-git-lido-config-neutra.json`. O `de` e o `para` do mutante das GIT_* herdadas, em `tests/mutantes/v0481-f1p2-c2b-3.json`, foram realinhados no mesmo commit (AR-12). Rodei com 1 processo: os três morreram.
8. **Regras.** `R-CUSTO`: nada novo, nenhuma chamada a mais. `R-NEUTRO`: as URLs do teste são fictícias (`dono/repo`, `outro/projeto`). O fragmento `changelog.d/v049-git-lido-config-neutra.md` está presente. Commits em Conventional Commits em português, o teste antes do conserto.

A1 e A2 da 1.ª rodada (recomendados, head 1c0b1928): o `safe.directory` e o `credential.helper` da config global sumiam do `git_lido`. Os dois foram resolvidos no delta, item 1 da revalidação.

## Revalidação no head eeb3ed2d (E1.743)
Delta lido: `forge-check parecer delta docs/reviews/v049-git-lido-config-neutra.md`, intervalo `1c0b1928..eeb3ed2d`, domínio `bin/forge_pareceres.py`, `changelog.d/v049-git-lido-config-neutra.md`, `tests/mutantes/v0481-f1p2-c2b-3.json`, `tests/mutantes/v049-git-lido-config-neutra.json` e `tests/test_forge_pareceres.py` (commits dfd5c684, 4a6600c6 e eeb3ed2d). Nada fora dele foi relido.

- ci: eeb3ed2d7d35d74659a9e22b822266fc0ffaa9b6 verde

`gh pr checks 1283` (rc 0): os runs 47637850520, 47638832404 e 47637850477 têm `headSha` eeb3ed2d e conclusão `success`, com as 10 partes da suíte, `instalação (python 3.14)` e `catraca (conferência)`. Pendente só `bateria (espera parecer)`.

1. **A1 e A2 da 1.ª rodada, resolvidos.** A nova `config_repassada` (bin/forge_pareceres.py:317) lê da config de sistema e da global só `credential.*` e `safe.directory` (lista positiva, `--no-includes`) e os repassa por `GIT_CONFIG_COUNT/KEY/VALUE`, que é escopo de comando. O git aceita `safe.directory` nesse escopo (config protegida), e o teste prova isso com o git real. `GIT_CONFIG_GLOBAL=/dev/null` e `GIT_CONFIG_NOSYSTEM=1` seguem na chamada principal (linha 337), então `insteadOf` e `include` ficam fora. A leitura roda dentro do `try`, e um `OSError` ou um timeout dela dá (128, ""), fechado.
2. **Testes novos.** `test_sonda_s1_credential_helper_da_config_global_segue` prova o `credential fill` pelo helper da global e, na mesma config, o `insteadOf` sem efeito. `test_safe_directory_da_config_global_segue` prova a recusa sem a chave e a leitura com ela, usando `GIT_TEST_ASSUME_DIFFERENT_OWNER` num `git` falso que só repassa ao real (checklist 12). Rodei `GitLidoConfigNeutra` e `ListaFechada`: 18 testes OK.
3. **Troca das linhas 384 e 397 (4a6600c6).** o literal de credencial da sonda passa a `campo, valor` e `f"{campo}={valor}"`, nas duas pontas (helper e asserção). A string montada é a mesma, e a asserção segue por linha exata (`in saida.splitlines()`). Não enfraquece.
4. **Isolamento de GIT_CONFIG_SYSTEM (eeb3ed2d).** O `git` falso do teste de `safe.directory` aponta `GIT_CONFIG_SYSTEM` para um arquivo vazio. Assim, um `safe.directory` na `/etc/gitconfig` do runner não passa pela `config_repassada` nem torna verde o `assertRaises` da recusa. As asserções não mudaram, e os testes antigos da classe estão intactos (o delta do arquivo só soma linhas).
5. **Mutantes (1 processo).** Os 4 de `tests/mutantes/v049-git-lido-config-neutra.json` morreram: as duas variáveis neutras e o repasse em `bin/forge_pareceres.py:337`, e o filtro de item vazio em `bin/forge_pareceres.py:325`. O realinhado de `tests/mutantes/v0481-f1p2-c2b-3.json` (GIT_* herdadas, linha 335) também morreu. `--cobertura --base 1c0b1928`: a linha 325 está coberta pela spec do pedido, e a outra spec está isenta fora do diff. `--conferir --base 1c0b1928`: o trecho de cada spec está no lugar.
6. **Tamanho e changelog.** São 14 linhas de código no delta, um comportamento só. O fragmento foi atualizado.

## Achados
- A3 (recomendado) bin/forge_pareceres.py:325 · Chave booleana sem valor na global (`[credential] useHttpPath`) sai do `-z` sem `\n` e vira VALUE vazio, que o git lê como false (sonda: global true, repassada false). Inverte o booleano, e a credencial pode falhar fechada. Cartão: repassar `true` quando não houver `\n`.

## Parecer
**Aprovado** no head `eeb3ed2d7d35d74659a9e22b822266fc0ffaa9b6`. Os meus A1 e A2 da 1.ª rodada estão resolvidos pela `config_repassada`, que é uma lista positiva e tem teste de comportamento para cada chave. A troca das linhas 384 e 397 é equivalente, e o isolamento de `GIT_CONFIG_SYSTEM` firma o teste de `safe.directory` sem enfraquecer nada. Os mutantes declarados morreram, e o CI do head está verde. A3 é recomendado e vira cartão depois do merge.
