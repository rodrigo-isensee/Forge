---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-sempre-atual
commit: 47da753e14b9c1d18ded57711f710548a133b480
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.237, PR 1186, I-186)

Diff `ad87d623..47da753e`: só `tests/test_sempre_atual.py` e o fragmento do changelog; nenhum código de produção, então não há linha de guarda nova nem mutante a declarar.

- ci: 47da753e14b9c1d18ded57711f710548a133b480 verde

## Critério → teste → resultado
| Obrigação (I-186) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| pids fictícios não colidem com o pid do teste | `ProcFalso` (pid = getpid()+n) e `ProcFalsoComPidPequeno` (getpid=10) | pid do teste igual a um fictício (10, 20) | passou |
| rodada em processo não depende de quem está acima do teste | `AncestralDaMaquina` (pai 2 `claude`, ambiente limpo; guarda segue valendo fora com `CLAUDECODE=1`) | ancestral `claude` com pid > 1 | passou |

## Cenários e resultado real
- Local, ambiente sem `CLAUDECODE` e `CLAUDE_CODE_ENTRYPOINT` (`env -u ...`), `python3 -m unittest tests.test_sempre_atual.ProcFalso ...ProcFalsoComPidPequeno ...AncestralDaMaquina ...ProcessoDeOutraParteDaSuite`: `Ran 12 tests ... OK`.
- Vermelho (a): `bin/forge-testes --vermelho ad87d623 --modulos test_sempre_atual` saiu `nenhum teste prova a mudança` (`base=ad87d62356a0 head=47da753e14b9`, 148 "passa na base"): a mudança é só de teste e esta máquina tem pid grande, então a colisão não se reproduz pela ferramenta. O vermelho vale pelas duas provas diretas abaixo, não pela ferramenta.
- Vermelho (b): o `ProcFalso` do commit base com `os.getpid` fixo em 10: `FileExistsError: .../proc-falso-.../10`, `FAILED (errors=1)`. Reproduz o I-186.
- Mutação (c): na cópia do head, tirei de `EmProcesso.rodar` o `mock.patch.object(fsa.fv, "_pai_e_nome", lambda pid: (0, ""))`; `AncestralDaMaquina` falha (`roda só no atalho do dono ... nunca de dentro do Claude`). Mutante morto.
- CI do head `47da753e`: todos os check-runs concluídos verdes (suíte 1 a 10/10, teto de pulados, instalação, catraca, passos, verificações longas), fora `bateria` e `bateria (espera parecer)`, que esperam o parecer.
- Carga abaixo de 8 antes de cada teste pesado; nada em segundo plano que reste.
