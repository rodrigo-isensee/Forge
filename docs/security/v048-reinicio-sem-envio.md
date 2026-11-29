---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-reinicio-sem-envio
commit: 34679731842a9984e0fd7f505ecfd7cbbe981cff
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (O6 PR-1, reinício sem envio), revalidação da volta 3 (E14.421)

Delta lido (`forge-check parecer delta`, `284bbd43..34679731`): no domínio só `scripts/jarvis-forge:266-267` (o status sobre a cópia passa a `--ignore-submodules=all`); fora do domínio, `tests/test_forge.py` (stub ajustado e `test_filter_do_submodulo_nao_roda_no_status`) e o mutante M28 em `tests/mutantes/v048-reinicio-sem-envio-4.json`. A rodada anterior fica no git (`e9f6f239`).

Gatilhos: execução fora do sandbox (o script roda no terminal do dono) sobre conteúdo gravável pelos agentes (`.git/config`, `.git/hooks` e `.git/modules` dos clones em `~/.forge-contrib`).

- ci: 34679731842a9984e0fd7f505ecfd7cbbe981cff verde

## Estado dos achados anteriores
- A5 (bloqueante): corrigido. `scripts/jarvis-forge:267` roda `git_copia "$d" status --porcelain -uno --ignore-submodules=all`. S9 refeito com a `git_copia` literal da `:248-252`, gitdir do submódulo em `.git/modules/s` e config que tenta forçar a descida (`submodule.s.ignore=none` na config e no `.gitmodules`, `diff.ignoreSubmodules=none`, `status.submoduleSummary=true`): nenhuma marca; controle sem a flag: marca criada (git 2.43.0). A opção de linha de comando vence a config e o `.gitmodules`, então o agente não a desliga pelo clone. O `rev-list` da `:265` e o `symbolic-ref` da `:270` seguem sem descer (conferido: nenhuma marca). Nenhum outro git da `recusar_se_nao_enviado` toca o submódulo.
- Teste do A5: `test_filter_do_submodulo_nao_roda_no_status` (repositório real, `absorbgitdirs`, filter na config do submódulo) passa; com a flag removida à mão ele falha pela marca ("o status desceu ao submódulo e rodou o filter dele fora do sandbox"), o mesmo que o M28 descreve.
- Cartão da rodada anterior (`scripts/jarvis-forge:236`, `symbolic-ref` fora da `git_copia` no Python da `copias_a_conferir`): segue aberto como cartão, fora do delta e sem caminho de execução.

Suíte: CI do PR #988 no head `34679731` todo verde (bateria, catraca, instalação, as 5 partes da suíte, teto de pulados). Rodei os 4 testes de segurança do script (`-k` submódulo, hook, busca preguiçosa, include): OK. `shellcheck scripts/jarvis-forge`: sem aviso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: shellcheck; gitleaks e semgrep ausentes no PATH (lacuna sem impacto neste delta, que não traz segredo nem dependência).
