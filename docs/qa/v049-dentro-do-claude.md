---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-dentro-do-claude
commit: 31e3588bd27dee90e81aaaff5d4018d6fc41f083
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 dentro_do_claude (PR 1185, I-130 e I-153)

- ci: 31e3588bd27dee90e81aaaff5d4018d6fc41f083 verde

Escopo testado: diff `58124e9e..31e3588b` (bin/forge_versoes.py, bin/forge-doutor, tests/sem_claude_ancestral.py, tests/test_doutor.py, tests/test_doutor_objetos_vazios.py, tests/test_sempre_atual.py, specs de mutantes, changelog). Sem plano antecipado: pedido de correção sem especificação nova; as obrigações são as das etapas E1.215 e E1.218 do pedido.

## Critério → teste → resultado
| Critério (pedido) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.215-a: a subida acha o bwrap/claude no /proc do namespace certo | `DentroDoClaude.test_subida_comeca_no_pai_do_proc_self`, `DentroSubidaDeVerdade.test_pai_bwrap_ou_claude_conta_sem_as_variaveis` | /proc/self que não abre (cai no getppid); pai bwrap, pai claude | passou |
| E1.215-b: a recusa diz o caso Flatpak e como seguir (`forge atualizar`) | `DentroNoAtualizar.test_dentro_pelo_bwrap_recusa_e_diz_a_saida_do_flatpak` | só o motivo bwrap diz Flatpak | passou |
| E1.215-b: idem na limpeza do cache do doutor | `DentroNaLimpezaDoCache.test_dentro_pelo_bwrap_so_avisa_e_diz_a_saida_do_flatpak` | nada apagado sem o "s" | passou |
| E1.215-c: dentro pelo claude não fala de Flatpak | `DentroNoAtualizar.test_dentro_pelo_claude_recusa_sem_falar_de_flatpak`, `DentroNaLimpezaDoCache.test_dentro_pelo_claude_so_avisa_sem_falar_de_flatpak` | motivo claude diferente de bwrap | passou |
| E1.215-d: fora passa da recusa (sem mock, processos de verdade) | `DentroNoAtualizar.test_fora_passa_da_recusa`, `DentroNaLimpezaDoCache.test_fora_oferece_o_conserto` | pai comum não conta | passou |
| E1.218: lançador traduz o pid pelo NSpid | `DentroDoClaude.test_lancador_acha_o_pid_do_teste_no_namespace_do_proc` | linha sem ":", pai 0, ancestral não achado | passou |
| E1.218: EmProcesso corta a subida acima do teste | `tests/test_sempre_atual.py` (CI do head) | variável do Claude ainda conta | passou no CI |

## Cenários e resultado real
- Módulos tocados rodados à mão (`DentroSubidaDeVerdade`, `DentroNoAtualizar`, `DentroNaLimpezaDoCache`, `DentroDoClaude`): 13 testes, OK.
- Vermelho antes do verde (`bin/forge-testes --vermelho 58124e9e881cc34374622e2aef913a74df8bada5 --modulos test_doutor,test_doutor_objetos_vazios`): `vermelho: base=58124e9e881c head=31e3588bd27d`; revertidos à base: bin/forge-doutor, bin/forge_versoes.py, changelog, tests/sem_claude_ancestral.py. Provam (8): as 5 novas de test_doutor (asserção), `test_ancestral_bwrap_sem_as_variaveis_conta_como_dentro` (asserção), `test_subida_comeca_no_pai_do_proc_self` (asserção), `test_lancador_acha_o_pid_do_teste_no_namespace_do_proc` (API ausente). A saída foi 1 por um só teste, `test_doutor.HookDoutor.test_abrir_em_menos_de_cem_ms_em_media` (H=falha, B=falha): teste de prazo de 100 ms que cai igual na base, sob a carga da rodada em série; isolado passou 2 de 2 (0,6 s e 0,85 s) e o CI do head está verde. Não é do diff: instável, reportado, sem bloqueio.
- Mutantes: `bin/forge-mutante --cobertura --base 58124e9e...` lista as condições mudadas (forge_versoes.py:545, 549, 551, 568; sem_claude_ancestral.py:54, 58, 60, 82) todas cobertas, e forge-doutor:288 tem DC-M6. Carga 1,3 (menor que 8). Rodada das duas specs: rc=0, DC-M1 a DC-M10 `morreu`, nenhum sobrevivente.
- Acessibilidade e E2E de navegador: não se aplica (ferramenta de linha de comando).

## Conferência da entrega
- `dentro_do_claude` continua devolvendo bool; `motivo_dentro_do_claude` e `aviso_do_flatpak` são novos. A recusa mantém rc=2 e "Não mudei nada".
- Risco residual, já dito na docstring: dissuasão, não fronteira; o terminal Flatpak segue indistinguível do sandbox, agora com a saída dita ao dono.
