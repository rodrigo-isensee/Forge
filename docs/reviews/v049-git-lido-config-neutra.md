---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-config-neutra
commit: 1c0b192844044ed776dec30d32c696f609a0c28f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049, git_lido com config neutra (PR #1283, E1.731)

A instância que revisa não é a autora (E1.721). Li o diff `17c9e53d..1c0b1928` (2 commits: a sonda `e0db6bbd` e o conserto), os chamadores do `git_lido` (`repositorio_do_remoto`, `tem_commit`, `lista_fechada`) e os dois usos de `lista_fechada` no `bin/forge-check` (2365 e 4719).

- ci: 1c0b192844044ed776dec30d32c696f609a0c28f verde

`gh pr checks 1283`: os runs 47607284792 e 47607284803 têm `headSha` 1c0b1928 e todos os jobs passaram, `instalação (python 3.14)` (e2e) incluso, junto das 10 partes da suíte e de `catraca (conferência)`. O rc 8 vem só de `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam os pareceres e o rótulo. Os `skipping` são os jobs de push na develop.

## O que foi conferido
1. **Escopo.** Faz o que o cartão GIT-LIDO-CONFIG-GLOBAL pede, nada além: `GIT_CONFIG_GLOBAL=os.devnull` e `GIT_CONFIG_NOSYSTEM=1` no ambiente do `git_lido`, e a docstring atualizada. O `git_sem_filtros` do forge-check fica fora, como o brief do autor manda.
2. **Desenho.** A config fica fora por variável de ambiente, e não por `-c`, o que é o certo: `-c` não anula as entradas `insteadOf` já lidas da global, e as duas variáveis cortam a leitura na origem. O `-c` de `SEM_CONFIG_DA_COPIA` continua valendo, porque a linha de comando é lida depois das variáveis. A config local da cópia segue lida, como antes (a cópia é o objeto da leitura).
3. **O que o git_lido perde da config do usuário.** Pela documentação do git, `safe.directory` só vale na config de sistema, na global e na linha de comando. O `credential.helper` (aqui, `gh auth git-credential` na global) também sai. As consequências estão em A1 e A2. Nos dois casos, o `publicar` falha fechado (Recusa por `origin` vazio), e a `lista_fechada` cai num caminho que o desenho M10.1 já tem. O Forge é público (`gh repo view`: PUBLIC): o `ls-remote origin` com a config neutra respondeu nesta cópia (rc 0, `17c9e53d refs/heads/develop`). Não consegui provar a sonda de `safe.directory` (o sandbox recusa o `chown`), então nenhum dos dois achados bloqueia.
4. **Tamanho (H1).** 3 linhas de código em `bin/forge_pareceres.py` (mais 2 de docstring), bem abaixo de 150, e um comportamento só.
5. **Testes.** `GitLidoConfigNeutra` traz um teste por variável. O ataque `insteadOf` vai num `$HOME/.gitconfig` temporário e num `GIT_CONFIG_SYSTEM` exportado por um `git` falso no PATH, que só repassa ao git real e não imita regra nenhuma (checklist 12). O ambiente é zerado com `mock.patch.dict(..., clear=True)` só com PATH e HOME (AR-4). Os dois testes chamam o caminho real, `repositorio_do_remoto`, e checam o comportamento, sem ler a fonte. Rodei `python3 -m unittest tests.test_forge_pareceres.GitLidoConfigNeutra tests.test_forge_pareceres.ListaFechada`: 16 testes OK. A sonda vermelha na develop 17c9e53d está no PR e no Histórico do autor; não a refiz.
6. **Desvio do arquivo de teste.** O brief do autor *sugeria* `tests/test_git_lido_config_neutra.py`. O autor pôs a classe em `tests/test_forge_pareceres.py`, o arquivo que já testa o módulo, para não mexer no mapa do `bin/forge-testes` (ALTERA_O_MAPA). Era só uma sugestão, e o arquivo existente é o lugar natural (o `--listar` já liga o módulo a ele). Aceito.
7. **Guardas e mutantes.** As linhas 322 e 323 trazem um mutante cada (M1 e M2, em `tests/mutantes/v049-git-lido-config-neutra.json`). O `de` e o `para` do C2B-M21 foram realinhados no mesmo commit (AR-12). Rodei com 1 processo: M1 e M2 morreram, e C2B-M21 também (`bin/forge_pareceres.py:321`). `--cobertura --base 17c9e53d`: nenhuma linha descoberta (só a isenção da spec da base). `--conferir --base 17c9e53d`: "o trecho de cada spec do diff está no lugar".
8. **Regras.** `R-CUSTO`: nada novo, nenhuma chamada a mais. `R-NEUTRO`: as URLs do teste são fictícias (`dono/repo`, `outro/projeto`). O fragmento `changelog.d/v049-git-lido-config-neutra.md` está presente. Commits em Conventional Commits em português, o teste antes do conserto. O item do Entregar do E1.721 (código, sonda, specs, fragmento, PR em rascunho) está todo nos commits.

## Achados
- A1 (recomendado) bin/forge_pareceres.py:322 · Sem a global, o safe.directory dela some: cópia de outro dono (devcontainer) faz o git_lido falhar; o publicar recusa (fechado), mas a lista_fechada vira None (dormente) enquanto o resto do forge-check lê. Cartão: medir e, se ocorrer, -c safe.directory=<raiz>.
- A2 (recomendado) bin/forge_pareceres.py:341 · Sai também o credential.helper da global: num origin privado (fork, projeto), ls-remote e fetch ficam sem credencial e a lista vem do ref local (caminho sem rede do M10.1). No Forge, público, não ocorre. Cartão: anotar no docstring ou recusar se o ls-remote falhar.

## Parecer
**Aprovado** no head `1c0b192844044ed776dec30d32c696f609a0c28f`. O conserto é mínimo e fecha o desvio do `origin` por `insteadOf` na config global e na de sistema. Os testes são de comportamento, um por variável, e os mutantes das duas guardas morreram. O CI do head está verde. A1 e A2 são recomendados: viram cartão depois do merge e nenhum bloqueia.
