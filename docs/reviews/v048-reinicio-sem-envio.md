---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-reinicio-sem-envio
commit: 284bbd43535ea5ce1583600d2dc150898b677c75
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (O6 PR-1, reinício sem envio), revalidação da volta 2 (E14.411)

Escopo: só o delta `6e3e4d29..284bbd43` sem o que veio da develop (o merge `062f4f62`), lido por `forge-check parecer delta docs/reviews/v048-reinicio-sem-envio.md`: `scripts/jarvis-forge`, `tests/mutantes/v048-reinicio-sem-envio-2.json`, `-3.json`, `-4.json` e `tests/test_forge.py` (commit `284bbd43`). Delta lido: a função `git_copia` e as três chamadas dela, a recusa da config por `--show-scope`, o falso do `git` com as proteções, os testes de repositório real das sondas S1, S3, S4, S5, S6 e S8, o HEAD solto e os mutantes M23 a M27.

## Parecer
Aprovado. Os achados deste parecer na volta 1 estão resolvidos:
- A3 do review: a recusa da `scripts/jarvis-forge:259-260` lê com `--show-scope` e o `awk` deixa passar só `local` e `worktree`; o `filter.lfs` e o `core.fsmonitor=true` do `~/.gitconfig` não recusam mais (teste `test_config_global_do_usuario_com_filter_nao_recusa_o_clone`, repositório real com `GIT_CONFIG_GLOBAL`, abre com rc=0; é a S1 da volta 1). O include da config local e a seção em maiúscula seguem recusados (S5 e S6, `test_comando_por_include_ou_secao_em_maiuscula_recusa`): o include herda o escopo de quem o inclui.
- A4 do review: o ramo `""` do `case` (HEAD solto) entra no `test_commit_local_em_branch_protegida_nao_sugere_envio`, com a mensagem `em HEAD solto, que não recebe envio` e sem `push origin`.
- A3 e A4 da segurança (volta 1): `rev-list`, `status` e `symbolic-ref` da cópia passam pela `git_copia` (`GIT_NO_LAZY_FETCH=1`, `--no-optional-locks`, `core.hooksPath=/dev/null`, `core.fsmonitor=false`, `protocol.ext.allow=never`); S3, S4 e S8 viraram teste com repositório real, sem marca. O mérito de segurança é do parecer dela.

Segurança, citada sem refazer (`R-SEGURANCA`): `docs/security/v048-reinicio-sem-envio.md` reprovou este mesmo head pelo A5 (status desce ao submódulo e roda o `filter.<x>.clean` da config do submódulo; correção proposta `--ignore-submodules=all` na `:266`). Este aprovado não cobre a correção dela: o novo head volta a este parecer pelo delta.

- Leitura: `git_copia` é pequena, nomeada pelo que faz e com o porquê de cada opção no comentário; o comentário da recusa diz que a global não conta. O falso do `git` só responde a `status`, `rev-list` e `symbolic-ref` com o prefixo completo das proteções e com `GIT_NO_LAZY_FETCH=1` (sem isso cai em `sem-protecao`): regra igual à do script, nome exato (checklist 12). A alternativa sem proteção no `symbolic-ref` atende a leitura da `:236` (Python da `copias_a_conferir`), que a segurança deixou como cartão.
- Tamanho: cerca de 15 linhas de código no delta, um comportamento (H1).
- Mutantes: `bin/forge-mutante --processos 1` nas specs `-2`, `-3` e `-4`: M15, M17, M23, M24, M25, M26 e M27 morreram. Uma guarda mudada, um mutante: o `if` da config (M15, M23), as quatro proteções da `git_copia` (M24 a M27) e o `core.fsmonitor=false` (M17, `de` atualizado). `--cobertura --base 062f4f62`: só `não coberto: scripts/jarvis-forge`, que é o aviso fixo para shell; as guardas foram conferidas à mão acima.
- Testes à mão: `python3 -m unittest tests.test_forge.JarvisForgeVigente`, 39 testes OK; `shellcheck scripts/jarvis-forge` sem aviso.
- ci: 284bbd43535ea5ce1583600d2dc150898b677c75 verde
