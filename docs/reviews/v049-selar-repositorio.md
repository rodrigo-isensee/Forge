---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 3170880d91f12c97be2c15d88db10c4b873e76f0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-selar-repositorio (PR 1558, revalidação E1.2554, volta 4)

Revalidação (H3) do review de 86910fa no head 3170880, só o delta. Instância distinta do autor.

Delta lido (`forge-check parecer delta docs/reviews/v049-selar-repositorio.md`, intervalo 86910fa6..3170880d, domínio código e testes): `bin/forge-check`, `changelog.d/v049-selar-repositorio.md`, `skills/checagem-do-brief/por-tema.md`, `tests/mutantes/v049-selar-repositorio-5.json`, `tests/test_selo_repositorio.py` (commits 7ad8a14f, 29fa5d94, 3170880d; o 4466dc15 é o meu parecer anterior).

## Parecer
Aprovado. O A2 do parecer anterior está resolvido:
- `copia_fora_do_sha` (`bin/forge-check:12359`): com `Repositório:` no cabeçalho e nenhuma linha que case `COPIA_NO_CODIGO` no corpo, reprova e devolve o texto sem regravar. A função só roda em brief de parecer (`corrigir_revisar_sha` sai antes fora de `ETAPAS_DE_PARECER`), e `linha_da_copia_local` sempre grava o texto canônico, então brief gerado não cai na guarda; sem `Repositório:`, nada muda.
- Minhas sondas viraram testes e reprovam: `test_s1_copia_sem_a_linha_canonica_reprova_na_funcao` (S1) e `test_s2_linha_da_copia_reescrita_com_o_sha_da_develop_reprova` (S2, rc=1, brief intacto). O ramo sem `Repositório:` tem `test_sem_repositorio_e_sem_a_linha_nao_reprova_na_funcao`.
- Mutantes da guarda `bin/forge-check:12359` em `tests/mutantes/v049-selar-repositorio-5.json`, um por operando: sem o operando do `Repositório:`, sem o `not linhas` e com a guarda desligada (`if False`). Rodei aqui os três com `bin/forge-mutante --ids`: os três morreram.
- A5 da segurança e sondas S7 a S9: o delta não toca as comparações literais (sha do `worktree add` e sufixo `-parecer-`); os testes S7 (ref), S8 (maiúsculas) e S9 (sha curto) seguem no módulo e passam reprovando. O fechamento do A5 é da segurança (`R-SEGURANCA`).

Resíduo aceito, sem achado: um brief com a linha canônica certa e outra linha reescrita fora dela passa, por desenho do A1 (citação de outra rodada não conta); a linha canônica, a que o agente segue, continua conferida.

Documentação (`por-tema.md`) e changelog batem com o código. Cerca de 6 linhas de código no delta, dentro do H1; commits em Conventional Commits. Rodei `python3 -m unittest tests.test_selo_repositorio` com ambiente limpo: 37 casos, OK.

- ci: 3170880d91f12c97be2c15d88db10c4b873e76f0 verde
Run `CI` 49809757281 no head: suíte 10/10, as 5 specs de mutação do diff (o `-5.json` incluso), instalação, verificações longas e `bateria (pareceres)`; `catraca (conferência)` do run 49809757299 verde. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
