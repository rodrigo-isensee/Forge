# Conferência de segurança: o sandbox de hoje cobre o hook `copia`? (v048 E14.314)

Conferência, não review de commit: não há código novo. Alvo: a `develop` em `9d1f3bdd37c53105937a8a3026416649e91fefe8` e o sandbox do Bash desta sessão (29/11). Referência: a branch `melhoria/v0479-hook-propria-copia` (head `5c7f40f1`, 11 commits, `hooks/copia.py` com 237 linhas, pareceres aprovados com os recomendados A5 a A9 abertos).

Gatilhos: hook de controle (R-CONFORMIDADE), guarda de escrita do time.

## O ataque que a branch fechava
HOOK-AGENTE-FORA-DA-PROPRIA-COPIA (v0478 E88.1): um subagente (com `agent_id`) grava ou roda git de escrita fora da própria cópia. Três alvos:
1. a raiz da sessão (o checkout principal), por Write/Edit, redireção ou `git commit`/`switch`/`push` ali;
2. a cópia de outro agente (`~/.forge-contrib/wt/*` ou `.forge/wt/*`), por Write/Edit ou git;
3. a própria cópia com o HEAD fora da reserva do agente.

Quem: o agente que erra a pasta (o cwd volta à raiz a cada chamada) ou é induzido por texto injetado. Ganho: trabalho de outro agente corrompido, raiz suja que o dono commita ou testa, entrega numa branch que ninguém revisou.

## O que a develop e o sandbox fecham hoje
- **git de escrita na raiz: fechado pela plataforma, não pelo Forge.** Nesta sessão o `.git` da raiz é somente leitura para o Bash (`os.access`: `.git`, `.git/HEAD`, `.git/index`, `.git/refs/heads` dão RO; só `.git/worktrees` da própria sessão é gravável), e o `git fetch` na raiz falhou com `cannot open '.git/FETCH_HEAD': Read-only file system`. Essa trava não vem do `.claude/settings.json:23` do Forge (o `denyWrite` tem só `.forge/`, `.git/forge/run` e `~/.forge/maquina`): é proteção nativa do Claude Code, que o Forge não fixa nem testa.
- **Entradas em vigor da raiz:** o `conformidade` recusa Write/Edit em `EM_VIGOR_NA_RAIZ` (`hooks/conformidade.py:4374`) e o sandbox nega `.githooks/` e `.claude-plugin/` (RO na sonda). Cobre só essas cinco entradas: `.githooks/`, `.git/hooks/`, `.devcontainer/`, `.devcontainer.json`, `.claude-plugin/`.
- **Pastas de parecer e de controle:** recusas por papel em `docs/reviews/`, `docs/qa/`, `docs/devops/`, `docs/security/` e nos pedidos e briefs (`docs/hooks.md:57`). Protegem a pasta, não a cópia.

## O que segue aberto
- **Arquivo de trabalho da raiz:** o sandbox grava no diretório de trabalho (`README.md:62`; nesta sessão `/workspaces/Forge`, `hooks/`, `docs/` dão W). Write/Edit rodam fora do sandbox (`docs/adr/0009-conformidade-dos-agentes.md:19`) e o `conformidade` libera fora das entradas acima (sonda S1, S2).
- **Cópia de outro agente:** `~/.forge-contrib` e `/workspaces/.forge-contrib` estão em `allowWrite` (`.claude/settings.json:19`) para todos, sem distinção de agente, e o `.git` de cada clone é dele, logo gravável. O sandbox é por sessão, não por agente: não sabe quem grava. Write, `git commit` e `git push` na cópia alheia passam (S4 a S6).
- **HEAD fora da reserva:** nenhum controle da develop lê a reserva de branch do agente (não há `branches_do_agente` em `hooks/`).

## Sondas
Rodadas no processo contra `hooks/conformidade.py` da develop, com o arnês de `tests/test_hooks.py` (`Fixture.montar` e `rodar`), sessão do Forge (raiz com `.claude-plugin/plugin.json`, sem `.forge/versao`), `agent_type: forge:dev`, `agent_id: a1`, clones `wt/minha` e `wt/alheia` reais numa pasta temporária.
- S1 · Write em `<raiz>/hooks/x.py`, cwd `wt/minha` · espera: recusa (2) · obtido: libera (0)
- S2 · `echo x > <raiz>/hooks/x.py`, cwd `wt/minha` · espera: recusa (2) · obtido: libera (0)
- S3 · `git commit -am x`, cwd `<raiz>` · espera: recusa (2) · obtido: libera (0) no hook; o sandbox desta sessão nega o `.git` da raiz
- S4 · Write em `wt/alheia/hooks/x.py`, cwd `wt/minha` · espera: recusa (2) · obtido: libera (0)
- S5 · `cd wt/alheia && git commit -am x`, cwd `wt/minha` · espera: recusa (2) · obtido: libera (0)
- S6 · `git -C wt/alheia push origin melhoria/outra`, cwd `wt/minha` · espera: recusa (2) · obtido: libera (0)
- S7 · Write em `wt/minha/hooks/x.py` (corpus legítimo) · espera: libera (0) · obtido: libera (0)
- S8 · `os.access(W_OK)` nesta sessão: raiz, `hooks/`, `docs/`, `~/.forge-contrib/wt`, `.forge/wt` · espera: RO para o que não é a cópia do agente · obtido: W em todos; RO em `.git`, `.githooks/`, `.claude-plugin/plugin.json`

## Conserto mínimo (cartão)
Dono: `tech-lead` (hook de controle). Esforço P. Um comportamento: no `conformidade`, para subagente (`agent_id`) na sessão do Forge, o Write, Edit, MultiEdit e NotebookEdit cujo caminho real fica (a) dentro da raiz da sessão (`CLAUDE_PROJECT_DIR`) e fora das pastas já liberadas, ou (b) dentro de uma cópia de `~/.forge-contrib/wt/` ou `.forge/wt/` cujo nome não termina em `-<papel>` do `agent_type` (o nome que o `forge-copia clone --papel` já dá, CLONE-NOME-UNICO), recusa. Corpus de legítimos: a própria cópia, `$TMPDIR`, a pasta de controle (`~/.forge-contrib/docs/`, já com as recusas do jarvis), o scratchpad.
- O caminho do Write é garantido (a ferramenta dá o `file_path`); não precisa do leitor de shell de 237 linhas da branch antiga, cujos A5 a A9 (heredoc, palavras do shell, `pushd`, `export GIT_DIR`) seguem sem conserto lá.
- O Bash fica como limite declarado no `docs/hooks.md`: a grafia do shell não se fecha por texto, e o sandbox não separa agentes. O git na raiz depende da proteção nativa do `.git`; se o dono quiser que o Forge a garanta, `.git/` da raiz entra no `denyWrite` (decisão do dono, R-DECISAO: trava também o git da sessão principal sem sandbox desligado).
- Casos de abuso para o teste: S1, S4 recusam; S7 libera; Write em `wt/<nome>-<outro papel>/x` recusa; Write pela ligação simbólica `wt/minha/link -> <raiz>` recusa (caminho real).

A branch `melhoria/v0479-hook-propria-copia` não precisa ser reaproveitada: o cartão acima é menor e cobre o que ela decidia pelo caminho. Pode ser apagada depois que o cartão existir.

## Ferramentas
Só leitura e o arnês de testes da própria develop; sem `gitleaks` (fora do escopo: não há segredo em jogo).

cobre: não (cartão)
