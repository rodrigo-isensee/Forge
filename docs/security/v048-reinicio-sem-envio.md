---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-reinicio-sem-envio
commit: 284bbd43535ea5ce1583600d2dc150898b677c75
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (O6 PR-1, reinício sem envio), revalidação da volta 2 (E14.413)

Delta lido (`forge-check parecer delta`, `6e3e4d29..284bbd43`, sem o que veio da develop): no domínio só `scripts/jarvis-forge` (`git_copia` nova, recusa da config com `--show-scope`, os três `git` da `recusar_se_nao_enviado` por `git_copia`); fora do domínio, os testes em `tests/test_forge.py` e os mutantes `-2` a `-4`. A rodada anterior fica no git (`a2c3e44d`).

Gatilhos: execução fora do sandbox (o script roda no terminal do dono) sobre conteúdo gravável pelos agentes (`.git/config`, `.git/hooks` e `.git/modules` dos clones em `~/.forge-contrib`).

- ci: 284bbd43535ea5ce1583600d2dc150898b677c75 verde

## Estado dos achados anteriores
- A3 (bloqueante): corrigido. `git_copia` (`scripts/jarvis-forge:248-252`) leva `--no-optional-locks` e `-c core.hooksPath=/dev/null`; S3 e S4 refeitos com a função copiada literal: `PASSOU`, nenhuma marca. Teste `test_hook_do_clone_nao_roda_no_status` (as duas variantes, repositório real) passa.
- A4 (bloqueante): corrigido. `GIT_NO_LAZY_FETCH=1` e `-c protocol.ext.allow=never`; S8 refeito: nenhuma marca (controle sem a função: marca criada). Sonda nova S10 (partial clone com remoto local e `remote.origin.uploadpack` com comando, transporte que não é `ext::`): nenhuma marca com `git_copia`; sem o `GIT_NO_LAZY_FETCH` a marca aparece, então é ele que fecha a família no git 2.43 desta estação. Teste `test_busca_preguicosa_do_clone_nao_roda_o_remoto` passa.
- Recusa da config só local e worktree (review A3): sem caminho novo. A config global e a do sistema não são graváveis pelos agentes no sandbox. Conferido que o `include.path` e o `includeIf` da config local saem com escopo `local` (S5 e uma variante com `includeIf.gitdir` e `filter.*.process`: `RECUSADO`) e que a config da worktree (`extensions.worktreeConfig` + `--worktree`) também é recusada. S6 (`[Filter "Y.z"]`): `RECUSADO`.
- HEAD solto (review A4): a sugestão de push não sai com branch vazia (`:271`); sem caminho novo.

## Achados
- A5 (bloqueante) scripts/jarvis-forge:266 · explorável: S9. O status desce ao submódulo do clone e roda o `filter.<x>.clean` da config dele (`.git/modules/<s>/config`, gravável pelo agente), que a recusa da `:259` não lê: comando no host fora do sandbox. Correção: `--ignore-submodules=all` no status.

## Sondas
- S9 · clone `r9` com submódulo `s`; `.gitattributes` `* filter=z` no submódulo; `git -C r9/s config filter.z.clean "sh -c 'touch .../M9; cat'"`; `touch -d '+2 sec' r9/s/a.txt`; `git_copia r9 status --porcelain -uno` (função literal) · espera: nada executado · obtido: M9 criada

## Detalhe
**A5 (alta).** O caminho é o do A1: um agente com instrução injetada monta no próprio clone um submódulo (gitlink, `.gitmodules` e o gitdir em `.git/modules/`) e grava o filter na config do submódulo; o dono, ao abrir o `jarvis-forge`, roda o status sobre o clone e o git executa o filter. As proteções da `git_copia` chegam ao processo filho do submódulo (o `-c` passa pelo ambiente: hooks, fsmonitor e busca preguiçosa seguem fechados), mas o filter vem da config local do submódulo, que a lista de negação da `:259` não lê. O `rev-list` e o `symbolic-ref` não descem ao submódulo (conferido: nenhuma marca). Correção mínima (dono: autor do PR, E14.265): no status da `:266`, `git_copia "$d" status --porcelain -uno --ignore-submodules=all` (conferido aqui: nenhuma marca). O Forge não usa submódulo, então a recusa não perde sujeira real. Caso de abuso a virar teste (repositório real no TMPDIR, como os atuais): o S9, sem marca. Esforço P. A lista de permissão da rodada anterior continua a forma robusta para a família, mas não é exigida.

**Cartão (fora do delta, sem caminho de execução):** `scripts/jarvis-forge:236` roda `git -C <clone> symbolic-ref --short HEAD` sobre a cópia de agente fora da `git_copia` (no Python da `copias_a_conferir`). Ler a ref não executa nada da cópia, então não bloqueia; para o objetivo "nenhum git sobre cópia fora da `git_copia`" ficar literal, passar as mesmas proteções ali.

Suíte: CI do PR #988 no head `284bbd43` todo verde (bateria, catraca, instalação, as 5 partes da suíte, teto de pulados). Rodei os 5 testes do delta (`-k`): OK. `shellcheck scripts/jarvis-forge`: sem aviso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: shellcheck; gitleaks e semgrep ausentes no PATH (lacuna sem impacto neste delta, que não traz segredo nem dependência).
