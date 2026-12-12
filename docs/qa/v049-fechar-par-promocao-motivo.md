---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-par-promocao-motivo
commit: 60a07ac863308aeb0495e960f3fcd02e111ae284
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049-fechar-par-promocao-motivo (E1.1654, PR 1418)

- ci: 60a07ac863308aeb0495e960f3fcd02e111ae284 verde

Head conferido: `gh pr view 1418` dá 60a07ac8 (rascunho). Sem parecer anterior no arquivo (`forge-check parecer delta` não achou o arquivo). Tudo `pass` no `gh pr checks`, fora `bateria (espera parecer)`, pendente por desenho; os `skipping` são de push na develop.

## Achados
- A1 (bloqueante) bin/forge-fechar:1813 · blob diferente da catraca (um dos casos do pedido) sem teste: trocar `except BaseException` por `except Exception` sobrevive, e o SystemExit do blob cairia no rc 1 culpando a versão (AR-1, AR-2)

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| catraca ilegível sai com o motivo, sem culpar a versão | FecharPromoverP1Motivo.test_catraca_que_nao_carrega_diz_o_motivo_e_nao_culpa_a_versao (sintaxe, ausente) | SyntaxError, arquivo ausente | passou; vermelho na base; M1 e M2 morrem |
| catraca com blob diferente do conferido | nenhum | blob diferente (SystemExit com texto) | SEM TESTE: A1 |
| versão fora de X.Y.Z segue com "não está na tabela" | test_versao_fora_de_x_y_z_diz_que_o_par_nao_esta_na_tabela | rc 1, sem "não consegui ler" | passou; M3 morre; passa na base (guarda de regressão da recusa) |
| os dois param no P1, sem P2 e sem promover | assert_parou_no_p1 (rc 1, P2 ausente, sem marca do promover) | parada antes do P2 | passou |
| versão X.Y.Z passa do P1 | test_versao_x_y_z_passa_do_p1 | par válido | passou |
| AR-4 | o teste usa o env de AmbienteFechar (sem GIT_*, sem CLAUDE_PROJECT_DIR) | ambiente do CI | conferido, sem herança nova |
| AR-5 | o python do P1 roda com -I | python3 -I -c mantido | conferido |

## Execução
- `python3 -m unittest tests.test_fechar_promover_dryrun tests.test_testes_tocados`: Ran 233 tests, OK (skipped=1: MedidaDaVagaPesada, /proc de outro namespace, do ambiente e fora deste diff). Com -I o `-m unittest` não acha `tests`; rodei sem -I.
- Vermelho: `bin/forge-testes --vermelho c47babc86d60d5988f9a417ec42c68965001ba00 --modulos test_fechar_promover_dryrun`:
  - `vermelho: base=c47babc86d60 head=60a07ac86330`, revertidos à base: bin/forge-fechar e o fragmento do changelog.
  - `test_catraca_que_nao_carrega_diz_o_motivo_e_nao_culpa_a_versao · H=ok · B=falha · prova (asserção)`; os outros dois do módulo novo passam na base (guardas de regressão da recusa).
  - `contagem: não prova (passa na base)=10; prova (asserção)=1`.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-fechar-par-promocao-motivo.json`, rc=0 (semáforo indisponível no sandbox; a máquina tinha folga e a rodada seguiu, forge-mutante não recusou):
  - `M1 · morreu · bin/forge-fechar:1815`
  - `M2 · morreu · bin/forge-fechar:1836`
  - `M3 · morreu · bin/forge-fechar:1837`
  - Morrem pelos testes declarados.
- `bin/forge-mutante --cobertura --base c47babc86d60d5988f9a417ec42c68965001ba00`: M1, M2, M3, IL-M69 e IL-M71 `coberta`; a spec v047-integracao-em-lote-9 foi ajustada ao trecho novo e segue coberta.
- Mutante meu, fora da spec: `except BaseException as e` por `except Exception as e` em par_de_promocao: os 3 testes de FecharPromoverP1Motivo passam, o mutante sobrevive. Causa: `carregar` recusa o blob diferente com `sys.exit("...recusado...")`, um SystemExit que só o BaseException pega. Pede teste com catraca.py de blob diferente do conferido (esperado: "não consegui ler", "recusado", sem "não está na tabela") e um mutante M4 na spec.
- Janela de carga: o cgroup não tem cpu.pressure; cpu.stat no início: usage_usec 42231060477. Sem E2E nem relógio nos testes, sem sensibilidade a carga.

QA não escreveu teste; o conserto é do autor.
