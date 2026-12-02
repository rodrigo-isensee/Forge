---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-git-objetos-vazios
commit: 56596b739fc50c0413fe7e4cf274e633c33af0fb
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048-git-objetos-vazios (E14.1170, PR 1108, revalidação da volta 1)

- ci: 56596b739fc50c0413fe7e4cf274e633c33af0fb verde

`gh pr checks 1108` no head: concluídos e verdes fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam parecer e rótulo (o `catraca` em falha e a `bateria (espera parecer)` pendente são os exigidos que aguardam; o merge exige todos). Suíte inteira não rerrodada; local, só o módulo afetado e os mutantes do delta.

Escopo incremental: o domínio do QA no delta (`forge-check parecer delta`, 87283f6a..56596b73) é `bin/forge_versoes.py`, `hooks/conformidade.py`, `tests/sem_claude_ancestral.py`, `tests/test_doutor_objetos_vazios.py` e as specs de mutantes. O resto do parecer anterior (tabela de obrigações do doutor) segue valendo e não foi relido.

A1 da 1ª rodada (Q32 sem `tests.test_doutor_objetos_vazios`): resolvido; o Q32 declara os dois módulos e morre.

## Critério → teste → resultado (delta)
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Leitura de objeto do `.git` pelo `rev-parse` segue livre (a recusa nova é da mesma regra `.git/`; review A1) | `AgenteBarrado.test_ln_lendo_objeto_pelo_rev_parse_segue_livre` (nome exato e curinga) | origem livre vs. objeto do `.git` | passou; cai na base |
| Ancestral `bwrap` sem as variáveis do Claude conta como dentro (sem mock, processo real com comm `bwrap`) | `DentroDoClaude.test_ancestral_bwrap_sem_as_variaveis_conta_como_dentro` | agente dentro do sandbox | passou; cai na base |
| Pid 1 `bwrap` conta mesmo com a subida cortada; `systemd` não | `test_pid_1_bwrap_conta_mesmo_com_a_subida_cortada` | pid 1 diferente de bwrap | passou; cai na base |
| Pai `bwrap` com outro pid 1 conta; pai `bash` não | `test_pai_bwrap_conta_com_outro_pid_1` | falso positivo | passou; cai na base |
| O lançador dos testes corta o pid 1 | `test_lancador_dos_testes_corta_o_pid_1` | teste sem claude ancestral | passou; cai na base |

Execução local no head: `python3 -m unittest tests.test_doutor_objetos_vazios` 15 testes OK.

## Vermelho antes do verde (`bin/forge-testes --vermelho 87283f6ad9fbd2d304aa1f65267b76e37408edb2 --modulos test_doutor_objetos_vazios`)
```
vermelho: base=87283f6ad9fb head=56596b739fc5 módulos=test_doutor_objetos_vazios (restrito por --modulos)
revertidos à base: bin/forge_versoes.py, docs/qa/..., docs/reviews/..., docs/security/..., hooks/conformidade.py, tests/sem_claude_ancestral.py
test_ln_lendo_objeto_pelo_rev_parse_segue_livre · H=ok · B=falha · prova (asserção)
test_ancestral_bwrap_sem_as_variaveis_conta_como_dentro · H=ok · B=falha · prova (asserção)
test_lancador_dos_testes_corta_o_pid_1 · H=ok · B=falha · prova (asserção)
test_pai_bwrap_conta_com_outro_pid_1 · H=ok · B=falha · prova (asserção)
test_pid_1_bwrap_conta_mesmo_com_a_subida_cortada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=10; prova (asserção)=5
```
Os 10 que passam na base são os da 1ª rodada (já provados lá), não os novos.

## Mutantes
`bin/forge-mutante --base 87283f6ad9fbd2d304aa1f65267b76e37408edb2 --processos 2 tests/mutantes/v048-git-objetos-vazios.json tests/mutantes/v048-git-objetos-vazios-2.json`
```
base=87283f6ad9fbd2d304aa1f65267b76e37408edb2 mb=87283f6ad9fbd2d304aa1f65267b76e37408edb2 rev=56596b739fc50c0413fe7e4cf274e633c33af0fb
apoio de teste no diff: tests/sem_claude_ancestral.py · todos os mutantes entram
OV-M1 · morreu · hooks/conformidade.py:1915
OV-M2 · morreu · bin/forge-doutor:309
OV-M3 · morreu · bin/forge-doutor:316
OV-M8 · morreu · bin/forge-doutor:314
OV-M4 · morreu · bin/forge-doutor:318
OV-M5 · morreu · bin/forge-doutor:328
OV-M6 · morreu · bin/forge-doutor:340
OV-M7 · morreu · bin/forge-doutor:344
OV-M9 · morreu · bin/forge-doutor:594
OV-M10 · morreu · hooks/conformidade.py:2184
OV-M11 · morreu · hooks/conformidade.py:2229
OV-M12 · morreu · bin/forge_versoes.py:551
OV-M13 · morreu · bin/forge_versoes.py:554
OV-M14 · morreu · tests/sem_claude_ancestral.py:63
```
14 de 14 mortos. Specs realinhadas, uma chamada por pedido (o `forge-mutante` recusa pedidos misturados), com `--ids`:
```
Q32 · morreu · bin/forge-doutor:594        (v0434-integracao-2.json)
G23 · morreu · hooks/conformidade.py:2184  (v046-...-4.json)
G24 · morreu · hooks/conformidade.py:2184
G31 · morreu · hooks/conformidade.py:2229  (v046-...-5.json)
G32 · morreu · hooks/conformidade.py:2229
```
`--cobertura --base 87283f6a...`: as 5 linhas de guarda mudadas (forge_versoes 551 e 554, conformidade 2184 e 2229, sem_claude_ancestral 63) têm mutante declarado (OV-M10 a OV-M14 e os G23/G24/G31/G32); nenhuma sem. Fila do GitHub conferida antes do envio: 0 esperando.

## Notas
- `forge-check proximo --etapa E14.1170` recusou a etapa de 4 dígitos (defeito conhecido, não bloqueia).
- `dentro_do_claude` é dissuasão, não fronteira (o próprio docstring o diz); a segurança é decidida pelo `security-engineer` (`R-SEGURANCA`).
