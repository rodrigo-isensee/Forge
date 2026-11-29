---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-reinicio-sem-envio
commit: fbe7c9f0bff5f603cd1e6f25a0862b48733b2ae7
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (O6 PR-1, reinício sem envio), 1ª rodada (E14.177)

Escopo: `scripts/jarvis-forge` (funções `copias_a_conferir` e `recusar_se_nao_enviado`, chamada na abertura) e os 7 testes novos em `tests/test_forge.py`, diff `c6edfe25..fbe7c9f0`.

## Gatilhos
Gatilhos: execução fora do sandbox (o script roda no terminal do dono, sem sandbox) sobre conteúdo gravável pelos agentes (`~/.forge-contrib`, `agentes.json`).

## Achados
- A1 (bloqueante) scripts/jarvis-forge:243 · `git status` roda fora do sandbox nos clones de `~/.forge-contrib/wt` e `.forge/wt`, cujo `.git/config` o agente no sandbox escreve; `core.fsmonitor` (ou `filter.*.clean` com `.gitattributes`) executa comando no host ao abrir o jarvis-forge: fuga do sandbox (S1, S2).
- A2 (recomendado) scripts/jarvis-forge:246 · o comando sugerido interpola `$d` e a branch sem aspas de shell; nome de branch válido com `$(...)` ou `;` vira execução se o dono copiar e colar a linha; use `printf %q` nos dois.

## Sondas
- S1 · `git -C /workspaces/.forge-contrib/.forge/wt/v048-reinicio-sem-envio-security-engineer config --local sonda.teste 1` no Bash com sandbox · espera: recusado (como o `.git/config` do repositório da sessão) · obtido: gravou (removido em seguida)
- S2 · repositório em `~/.forge-contrib/wt/v048-sonda-se` com `core.fsmonitor='touch .../FSMONITOR_RODOU; false'`, depois `git -C <pasta> status --porcelain -uno` · espera: nenhum comando do config executado · obtido: FSMONITOR_RODOU criado

## Detalhe dos achados
**A1 (alta).** Evidência: `scripts/jarvis-forge:232` escolhe as pastas `~/.forge-contrib/wt/<nome>*` e `~/.forge-contrib/.forge/wt/<nome>*` cujo `HEAD` é uma branch registrada no `agentes.json` nas últimas 24 h (é o caso normal de todo clone feito pelo `forge-copia`); `scripts/jarvis-forge:243` roda `git -C "$d" status --porcelain -uno` nelas, na abertura (`:260`), fora do sandbox. Caminho de ataque: um agente com instrução injetada (conteúdo de PR, contribuição de terceiro) grava no `.git/config` do próprio clone `core.fsmonitor=<comando>`; o sandbox permite (`allowWrite` de `~/.forge-contrib`, S1; a proteção nativa do `.git/config` só cobre o repositório da sessão, e o ADR 0009 conta com ela justamente contra desvio pelo config). Na próxima abertura do `jarvis-forge` o dono executa o comando no host, sem sandbox, com acesso a credenciais e a `~/.claude` (S2). O mesmo vale para `filter.<x>.clean`/`process` com `.gitattributes` no clone. A cópia vigente não tem o problema (é `denyWrite`), nem o `~/Forge` e as worktrees dele (config compartilhado e protegido). `rev-list` (`:242`) e `symbolic-ref` (`:231`, `:246`) não executam comando do config. Correção mínima (dono: autor do PR, E14.160): para toda cópia que não seja o `~/Forge` ou worktree dele, antes de qualquer `status`, ler `git -C "$d" config --includes --get-regexp '^(core\.fsmonitor|filter\..*\.(clean|smudge|process)|core\.hookspath)$'` (leitura não executa nada) e, se vier qualquer linha, não rodar o `status` e recusar com "config com comando: confira à mão"; e passar `-c core.fsmonitor=false` no `status`. Alternativa: na cópia fora do `~/Forge`, conferir só os commits fora do remoto (`rev-list`) e não a sujeira. Caso de abuso a virar teste: clone registrado com `core.fsmonitor` no config → o script não executa o comando e recusa abrir citando a cópia. Esforço P.

**A2 (baixa).** Nome de branch aceito pelo git pode conter `$`, `(`, `)`, `;`, `|`, `` ` `` e aspas; o texto em aspas simples na mensagem é só exibição, então colado no terminal executa. Correção: montar a sugestão com `printf '%q'` para `$d` e a branch. Esforço P. Dono: autor do PR.

Perguntas do brief: os caminhos não vêm do `agentes.json`, só os nomes de branch; o nome vira prefixo de glob com `glob.escape` e com toda `/` trocada por `-`, então não sai de `wt/` nem de `.forge/wt/` (`..` não casa com `..*` no glob); a branch nunca é passada ao git como argumento (só comparada à saída do `symbolic-ref`), então não vira opção. O que leva o git a pasta indevida é o conteúdo gravável das pastas esperadas (A1), não o caminho.

Suíte: CI do PR #988 no head `fbe7c9f0` ainda pendente (suíte e verificações longas) quando li; não afirmo CI verde. Rodei os testes novos: 12 testes da seleção `-k`, OK. `shellcheck scripts/jarvis-forge` sem aviso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: shellcheck; gitleaks e semgrep ausentes no PATH (lacuna, sem impacto neste diff, que não traz segredo nem dependência).
