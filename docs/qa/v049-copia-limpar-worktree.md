---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-worktree
commit: a29916d73904a64dc8cefdd35ac75929e97828bb
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049-copia-limpar-worktree (E1.2955, PR 1600, revalidação)

Aprovado. O único achado da rodada anterior (A1, guarda removida sem mutante) está resolvido: a volta E1.2953 declarou a guarda em `isentas`, com motivo. O resto do parecer anterior (ac4892b4: critérios, vermelho antes do verde, 7 mutantes) segue valendo, pois o delta não toca código nem teste.

- ci: a29916d73904a64dc8cefdd35ac75929e97828bb verde

## O que mudou (`forge-check parecer delta`, ac4892b4..a29916d7)
Um arquivo no domínio do QA: `tests/mutantes/v049-copia-limpar-worktree.json`, com o bloco novo `isentas` (guarda `git worktree remove ... .returncode` de `bin/forge-copia:670` da base). Nada de código de produção nem de teste.

## Julgamento da isenção
- Substituição real: na base, `apagar` chamava `git worktree remove` e só devolvia 1 em falha; no head, o `limpar` da worktree renomeia para o `.lixo` pelo fd e faz rmtree pelo fd, sem `git worktree remove` nem `prune` (`bin/forge-copia:1058-1082`). A guarda da base não tem mais equivalente a mutar.
- As guardas que a substituem têm mutantes próprios, e os citados no motivo existem na spec (linhas 670, 678, 702, 704, 706, 714, 718).
- afrouxamento real: não. A guarda foi trocada por outra mais forte (confere o inode movido, volta ao nome se mudou), e a prova de que a base nunca é chamada está em `test_sai_pelo_fd_sem_git_worktree_remove_nem_prune`.

## Execução
- `bin/forge-mutante --cobertura --base dd93e13f1457f6d8df2130c3a25dc02c361a9b7c`: a linha antes "apagada" sai `isenta · bin/forge-copia:670(base) · guarda substituída ...`; as demais, `coberta`. Nenhuma `apagada`.
- `bin/forge-mutante tests/mutantes/v049-copia-limpar-worktree.json --base ac4892b422032f72ef641bcc1a6cecfc4b91d4c5` (rev a29916d73904): sete mutantes, todos `morreu` (cinco com `(erro)` sob o mutante e o controle verde, que vale como morte).
- `python3 -m unittest tests.test_forge_copia`: 170 testes, OK, rc=0 no a29916d7 (PQ-2).
- CI (`gh pr checks 1600`, head a29916d7): suíte partes 1 a 10, mutação das specs do diff, `catraca (conferência)`, `catraca`, `bateria (pareceres)`, instalação e demais verdes; só `bateria (espera parecer)` pendente, que aguarda este parecer.
- Janela de carga, acessibilidade e E2E: não se aplicam (CLI, sem medida de velocidade); a rodada de mutantes viu load1/nproc 0.00.
