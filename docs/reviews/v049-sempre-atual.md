---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-sempre-atual
commit: 47da753e14b9c1d18ded57711f710548a133b480
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.236, PR 1186, I-186)

## Escopo lido
- Diff `origin/develop...47da753e`: `tests/test_sempre_atual.py` (+39 -9) e `changelog.d/v049-sempre-atual.md`. Só teste e fragmento; nenhum código de produção, nenhuma guarda nova em `bin/` (sem mutante declarado a exigir).
- `ProcFalso.processo` cria o pid fictício em `os.getpid() + pid` e devolve a pasta; os chamadores (`test_cwd_ilegivel...` e `ProcessoDeOutraParteDaSuite.test_processos_de_interesse_le_os_pids_de_pids_do_proc`) passam a usar a pasta e o nome devolvidos, sem pid literal. `ProcFalsoComPidPequeno` repete os casos com `os.getpid` fixo em 10, o pid que o namespace do sandbox dá.
- `AncestralDaMaquina`: com `_pai_e_nome` dublado em (2, "claude"), a rodada em processo (`EmProcesso.rodar`) atualiza; fora dela, com o ambiente limpo (`clear=True`), `motivo_dentro_do_claude()` dá "claude"; com `CLAUDECODE=1` a rodada sai 2. O pai 2 é necessário: a subida em `bin/forge_versoes.py:545-546` só anda com pid > 1. O ambiente limpo explica o vermelho no CI e o verde local relatado pelo autor (com `CLAUDECODE` herdado, o motivo seria "ambiente").

## Verificações
- ci: 47da753e14b9c1d18ded57711f710548a133b480 verde
- Run 47323426707 com headSha conferido, `completed success`; só `bateria (espera parecer)` pendente, que espera este parecer.
- Testes tocados, com `env -u CLAUDECODE -u CLAUDE_CODE_ENTRYPOINT`, carga abaixo de 8: `ProcFalso`, `ProcFalsoComPidPequeno`, `AncestralDaMaquina`, `ProcessoDeOutraParteDaSuite`: `Ran 12 tests ... OK`.
- Mutante 1 (à mão, revertido): `processo` volta a `self.proc / str(pid)` → `ProcFalsoComPidPequeno`: `FAILED (errors=1)` (colisão com o pid 10). Morto.
- Mutante 2 (à mão, revertido): `EmProcesso.rodar` sem o dublê de `_pai_e_nome` → `AncestralDaMaquina`: `FAILED (failures=1)`. Morto: o teste prende a neutralização do ancestral da rodada em processo.
- Checklist (leitura): faz o que o I-186 pede, sem mais; nenhum falso de `git`/`gh` tocado; sem flag; commits com mensagem clara (`test(...)` e `merge:`).

## Parecer
Aprovado. Correção só de teste, pequena e coerente: os pids fictícios deixam de depender do pid real do processo e a classe com pid pequeno reproduz o caso do sandbox; o teste do ancestral prova os dois lados (rodada em processo livre, guarda valendo fora) com o ambiente limpo, e os dois mutantes morrem.
