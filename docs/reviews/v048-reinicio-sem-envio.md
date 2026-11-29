---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-reinicio-sem-envio
commit: 6e3e4d29cbb81efd2f6234d2758607a504c6c3b0
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (O6 PR-1, reinício sem envio), revalidação da volta 1 (E14.203)

Escopo: só o delta `fbe7c9f0..6e3e4d29`, lido por `forge-check parecer delta docs/reviews/v048-reinicio-sem-envio.md`: `changelog.d/v048-reinicio-sem-envio.md`, `scripts/jarvis-forge`, `tests/mutantes/v048-reinicio-sem-envio-2.json`, `tests/mutantes/v048-reinicio-sem-envio-3.json` e `tests/test_forge.py`. A 1.ª rodada (head `fbe7c9f0`) aprovou com A1 e A2 recomendados; esta volta trata os dois e os A1 e A2 da segurança.

## Achados
- A3 (bloqueante) scripts/jarvis-forge:251 · o `git config --get-regexp` lê todos os escopos: `filter.lfs.*` do `git lfs install` ou `core.fsmonitor=true` no ~/.gitconfig recusam toda cópia de agente, mesmo limpa, e a sessão não abre; leia só a config local e a da worktree (`--show-scope` ou `--local`) (S1).
- A4 (recomendado) tests/test_forge.py:2942 · o ramo `""` (HEAD solto) do `case` da `scripts/jarvis-forge:263` não tem teste; só develop, homolog e main passam por este teste.

## Sondas
- S1 · clone de agente real sem filter nem fsmonitor na configuração local do clone, a configuração global do usuário com filter.lfs (clean e process), `jarvis-forge --sem-tmux` · espera: sem `config local com comando` · obtido: `recusado: <clone> (config local com comando: ...)`, rc=1, não abriu

## Parecer
Reprovado pelo A3. O resto do delta resolve o que pediu:
- A1 do review: em develop, homolog, main e HEAD solto a mensagem manda conferir com `log` e levar os commits a uma `melhoria/*` com `switch --no-track -c`, sem `push`; coerente com `R-FLUXO` e o pre-push.
- A2 do review: sem agentes.json, ou `arquivo_de_estado` que devolve `None`, fica em silêncio; leitura que falha (vigente sem `hooks/agentes.py`, JSON torto, timeout) avisa numa linha no stderr. Testado.
- A2 da segurança: `printf %q` no caminho e na branch das mensagens, com teste de espaço e `;`.
- A1 da segurança: a recusa por config e o `-c core.fsmonitor=false` funcionam no caso local (testes de abuso com repositório real no TMPDIR, marca não criada); a forma da leitura da config é o A3. A segurança reprovou o mesmo head pelo `post-index-change` e pelo `ext::` na busca preguiçosa (A3 e A4 de `docs/security/v048-reinicio-sem-envio.md`); cito, sem refazer (`R-SEGURANCA`). A correção deles pode trocar o mecanismo da `:251` e da `:257`; o A3 deste parecer vale para qualquer lista de negação que leia a config.
- Tamanho: cerca de 30 linhas de código no delta, um comportamento (H1).
- Mutantes: `bin/forge-mutante` nas specs `-2` e `-3`: M14 a M22 morreram (M1 a M11 seguem mortos; M12 e M13 equivalentes, como na 1.ª rodada). Cada guarda nova do diff (`if` da config, `continue`, `-c core.fsmonitor=false`, o `case`, os dois `printf %q`, o `if arquivo is None`, o `|| echo` do aviso) tem um mutante.
- Testes à mão: `python3 -m unittest tests.test_forge.JarvisForgeVigente` em ambiente limpo, 35 testes OK; `shellcheck scripts/jarvis-forge` sem aviso.
- O falso do `git` só encaminha ao git real pela `-C <STUB_COPIA>` exata (checklist 12); o ambiente do teste zera a config global, por isso a suíte não vê o A3.
- CI: o run do `6e3e4d29` foi cancelado pelo envio do parecer de segurança (`a2c3e44d`, só `docs/security/`); o do descendente seguia pendente na leitura. Sem linha `ci:`, que o reprovado não exige.
