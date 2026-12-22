---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pqdemerge-hermetico
commit: 5c27665e18f8ed73dd6ded8a66079dfdb79ae4c8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (E1.3265, PR 1649: PqDeMerge hermético), revalidação da volta 1 (E1.3271)

1.ª rodada: aprovado em 8f464faeb4cd88987cfd1a1609690ffe976e1303 sobre ecf6af7b6. Nesta rodada li só o delta de `forge-check parecer delta docs/reviews/v049-pqdemerge-hermetico.md` (`ecf6af7b6..5c27665e1`): `tests/remoto_local.py` (novo), `tests/test_forge.py` (`ConferirBrief.test_gerar_cita_as_decisoes_por_referencia_e_traz_a_marca_e_as_provas`), `tests/test_volta_por_delta.py` (`PqDeMerge`) e `changelog.d/v049-pqdemerge-hermetico.md`. Nenhuma linha de produção; nenhuma guarda de código muda, então não há mutante a declarar.

## Achados
- A2 (recomendado) tests/test_volta_por_delta.py:20 · o import de `remoto_sem_manutencao` ficou sem uso depois que o `setUp` do `PqDeMerge` passou ao `repo_com_remoto`; tirar o import.
- A3 (recomendado) tests/test_forge.py:5316 · o `rodar` do `ConferirBrief` herda as `GIT_*` do ambiente (`com_gh_falso()` sobre `os.environ`); sob um hook que exporta `GIT_DIR`, o `gerar` iria ao repositório real e não ao do teste. Linha anterior ao diff; vira cartão.

## Parecer
Aprovado. O A1 da 1.ª rodada está resolvido: o subteste de merge afirma a recusa do P2 (`sem parecer para o pedido ... (R-REVIEW)`) e recusa `BRIEF-BASE-ATUAL-CONFERIDO` na saída.

1. **Nenhum teste perdeu força.** O `PqDeMerge` mantém todas as asserções aprovadas e ganha duas. No `ConferirBrief`, as asserções não mudam; só o `cwd` das duas chamadas do `gerar` passa a ser o repositório do teste. Sonda com o remoto um commit à frente do `origin/develop` local (mutação no `repo_com_remoto`, numa cópia em scratch): o `PqDeMerge` fica vermelho (3 falhas, `codigo`, `review` e sem etapa); a cópia sem a mutação fica verde. As etapas de merge seguem recusadas pelo P2 também com a base atrasada, o que mostra que a nova asserção mede o motivo certo.
2. **O apoio não vaza ambiente.** O `_git` de `tests/remoto_local.py` roda com `sem_git_herdado(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)`: sem `GIT_*` herdadas, sem config global nem de sistema e sem manutenção automática; o bare recebe `remoto_sem_manutencao`; identidade só no config local do repositório do teste; tudo dentro da pasta temporária que o chamador limpa (`addCleanup` no `ConferirBrief`, o `home` do `PqDeMerge`). Sonda com um `git` de registro na frente do PATH, rodando os 3 testes tocados: todo `ls-remote` sai de `<tmp>/forge-brief-remoto-*/repo` ou de `<tmp>/forge-vv2-pq-*/repo`, nenhum do repositório real. O A3 fica fora do apoio e já existia antes do diff.
3. **Duplicação.** O mesmo código de montagem, que antes estava só no `PqDeMerge`, agora fica num só lugar, `repo_com_remoto`, e os dois testes que rodam `gerar --branch` passam a usá-lo.

Testes tocados, locais: `ConferirBrief.test_gerar_cita_...` e `PqDeMerge` (3 testes), OK. Commits em Conventional Commits; fragmento de changelog atualizado para cobrir os dois testes. Item bem abaixo do teto H1 (só teste).

- ci: 5c27665e18f8ed73dd6ded8a66079dfdb79ae4c8 verde
