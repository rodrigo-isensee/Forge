---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-par-promocao-motivo
commit: 9285a659d373754a433d0417b9d6351e82445b66
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049-fechar-par-promocao-motivo (E1.1681, PR 1418, revalidação)

- ci: 9285a659d373754a433d0417b9d6351e82445b66 verde

Revalidação do delta 60a07ac8..9285a659, depois do parecer reprovado em 60a07ac8 (A1: blob diferente da catraca sem teste). O delta toca código: `bin/forge-fechar` (+3 linhas: o stderr da catraca vira uma linha e guarda os últimos 300 caracteres), 2 testes novos em `FecharPromoverP1Motivo` e 3 mutantes novos na spec. O remoto já tinha, depois de 9285a659, só commits de parecer (segurança 9e3c21db, review 987cf212; `git diff 9285a659 987cf212` só em `docs/reviews/` e `docs/security/`), sem código novo. CI do `commit:` conferido nos check-runs do próprio 9285a659: todos `success` (os `skipped` são de push na develop), fora `bateria (espera parecer)`, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| catraca ilegível (sintaxe, ausente) sai com o motivo, sem culpar a versão | `test_catraca_que_nao_carrega_diz_o_motivo_e_nao_culpa_a_versao` | SyntaxError, arquivo ausente | passou; vermelho na base; os mutantes do rc 2 e do `die` morrem |
| catraca de blob diferente (SystemExit com texto) sai com "recusado", sem culpar a versão (A1 anterior, fechado) | `test_catraca_de_blob_diferente_da_develop_diz_recusado_e_nao_culpa_a_versao` | blob diferente | passou; vermelho na base; o mutante do `except Exception` morre |
| stderr da catraca fora da exceção: uma linha, últimos 300, sem linha forjada | `test_stderr_da_catraca_vira_uma_linha_com_os_ultimos_300` | 500 caracteres, `\r`, ESC, linha `[P2]` forjada | passou; vermelho na base e no 60a07ac8; os 2 mutantes da sanitização morrem |
| versão fora de X.Y.Z segue com "não está na tabela" | `test_versao_fora_de_x_y_z_diz_que_o_par_nao_esta_na_tabela` | rc 1 sem "não consegui ler" | passou; o mutante do `die` do par fora da tabela morre; passa na base (guarda de regressão) |
| os dois param no P1, sem P2 e sem promover | `assert_parou_no_p1` nos testes de recusa | parada antes do P2 | passou |
| X.Y.Z válida passa do P1 | `test_versao_x_y_z_passa_do_p1` | par válido | passou |
| AR-4 (o teste não herda o ambiente do CI) | `AmbienteFechar` (env sem `GIT_*` nem `CLAUDE_PROJECT_DIR`); o teste novo só tira `FORGE_FECHAR_COPIA_LIVRE` | ambiente | conferido, sem herança nova |
| AR-5 (python com -I onde decide) | o carregar segue em `python3 -I -c` (bin/forge-fechar:1810) | -I | conferido |
| AR-1 e AR-2 (cada guarda cai sem a sua) | 6 mutantes, abaixo | n/a | todos morrem |

## Execução
- `python3 -m unittest tests.test_fechar_promover_dryrun tests.test_testes_tocados`: `Ran 235 tests in 130.596s`, `OK (skipped=1)` (MedidaDaVagaPesada, `/proc` de outro namespace de pid no sandbox, fora do diff). Os 5 de `FecharPromoverP1Motivo` à parte: `Ran 5 tests`, `OK`. A suíte inteira roda no CI do PR; a bateria do head está verde (acima).
- Vermelho, à mão (`bin/forge-testes --vermelho` não rodado: a carga da máquina estava no teto). `bin/forge-fechar` da base c47babc8 com os testes do head: `FAILED (failures=3, errors=1)`; caem o do blob diferente, o do stderr (ERROR) e os dois casos (sintaxe, ausente) do da catraca ilegível; os outros 2 passam na base (guardas de regressão). Com o `bin/forge-fechar` de 60a07ac8: `FAILED (failures=1)`, cai só o do stderr; o do blob passa (a guarda do `BaseException` já existia, o teste a prende). Árvore refeita com `git checkout` depois, `git status` limpo.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-fechar-par-promocao-motivo.json` recusou pela carga: `forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`, rc=2. Os 6 mutantes da spec foram então aplicados à mão, um por vez (troca `de` → `para` da spec, só o teste declarado, `git checkout` depois):
  - `sys.exit(2)` → `sys.exit(1)` na catraca que não carrega, teste da catraca ilegível: `FAILED (failures=2)`, rc 1, morreu.
  - `[ "$r" = 1 ] || die` → `true || die`, mesmo teste: `FAILED (failures=2)`, rc 1, morreu.
  - `die` do par fora da tabela → `true`, teste da versão fora de X.Y.Z: `FAILED (failures=1)`, rc 1, morreu.
  - `except BaseException` → `except Exception` (bin/forge-fechar:1813), teste do blob diferente: `FAILED (failures=1)`, rc 1, morreu; é o meu achado de 60a07ac8, agora coberto.
  - teto de 300 (`[ "${#motivo_par}" -le 300 ] ||` → `true ||`, bin/forge-fechar:1819), teste do stderr: `FAILED (failures=1)`, rc 1, morreu.
  - sanitização (`${motivo_par//[[:cntrl:]]/ }` → `${motivo_par}`, bin/forge-fechar:1818), teste do stderr: `FAILED (failures=1)`, rc 1, morreu.
  - Cada um morre pelo teste declarado na spec; nenhum sobrevive.
- `bin/forge-mutante --cobertura --base 60a07ac863308aeb0495e960f3fcd02e111ae284`: `coberta · bin/forge-fechar:1819` e `coberta · bin/forge-fechar:1818`; nenhuma linha de guarda do delta sem mutante.
- Janela de carga (cgroup, sem `cpu.pressure`; `cpu.stat`): início `usage_usec 58864838633`, fim `usage_usec 59589176605`, `nr_throttled 108034` no fim. Os testes não dependem de relógio nem de E2E; as rodadas foram sequenciais.

QA não escreveu teste nem código; o parecer só mede o delta.
