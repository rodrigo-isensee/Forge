---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora-gerador
commit: 3b2d64b9c1e64d7d1c9b61743503059561a95cf0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2357, PR 1511, revalidação)

Escopo: o delta da volta E1.2342, lido por `forge-check parecer delta` (fd9ba7a1..3b2d64b9). No meu domínio só entra `bin/forge-check`; changelog, specs de mutante e o teste ficam fora. A rodada anterior está no git.

## Gatilhos
Gatilhos: controle do Forge (gerador de brief, texto que vira comando do agente), integridade do portão de parecer (sha revisado)

## Estado dos achados anteriores

- A1 (bloqueante): fechado. Com `--codigo-em`, o Revisar-sha sai de `sha_a_revisar(codigo_em, "refs/heads/<branch>")` (bin/forge-check:11844) e o Base-sha de `base_sha_real(codigo_em, …, "refs/heads/")` (:11835). O controle não entra mais. A sonda S1 virou caso: `test_revisar_sha_e_base_sha_saem_do_repositorio_do_codigo`, que passa.
- A2 (bloqueante): fechado. A cópia do parecer agora é `worktree add --no-track -b <ramo> <cópia> <sha40>` e a do autor sai de `refs/heads/<base>` (bin/forge-check:11769). O sha fecha a sombra de tag e a corrida juntas. A sonda S2 virou caso: `test_tag_homonima_nao_sombreia_a_branch`, com tag homônima da branch e da base, que passa.

## Lido no delta sem achado

- **Ramo do parecer (:11848):** `<branch>-parecer-<papel>-<sha12>`. No comando da cópia ele só aparece quando `copia_sugerida` aceitou o papel (`[a-z0-9][a-z0-9-]*`) e a branch (forma `branch` mais `check-ref-format`). Assim o nome é uma ref válida, sem metacaractere e sem `-` no início. O sha vem depois de `-b`, então não vira opção.
- **Texto do envio (:11899):** sondei o papel com crase, `$( )`, espaço, `:`, `..` e `-` no início. Com esses valores a linha de cópia não sai (é recusada). Só a linha de envio leva o ramo, e como nome citado, não como comando. O `--destino` já ia cru ao cabeçalho `Agente destino:` antes da volta, e quem o escolhe é o Jarvis. Sem caminho de ataque, não abro achado.
- **`ref_publicada` com ref cheia:** procura `refs/remotes/origin/refs/heads/<branch>`, que não existe, e cai na ref local. Só quem já escreve no repositório do código cria essa ref, e essa pessoa já move a branch.

- ci: 3b2d64b9c1e64d7d1c9b61743503059561a95cf0 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei só `tests.test_brief_repo_fora_gerador` (16 testes, OK) e as sondas do papel, em pasta temporária. A suíte inteira fica no CI, verde no Revisar-sha: suíte 10/10, instalação, bateria e mutação das specs do diff. `bateria (espera parecer)` e `catraca (espera rótulo)` estão pendentes.
