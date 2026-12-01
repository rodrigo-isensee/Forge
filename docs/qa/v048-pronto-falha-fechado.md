---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-pronto-falha-fechado
commit: e64c40c9ec357c16379dd1d4af85f39a7ef79ce5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 (E14.1174), o pronto rápido das stacks falha fechado e nome com hífen vira caminho (PR 1114)

Diff contra a develop (`e38e7371`): `stacks/python/pronto.md`, `stacks/node-react/pronto.md`, `tests/test_prepush_k152.py`, `tests/test_forge.py`, `tests/mutantes/v048-pronto-falha-fechado.json`, fragmento de changelog.

## Achados
- A1 (recomendado) tests/mutantes/v048-pronto-falha-fechado.json:1 · o diff põe `--line-prefix=./` em 5 pontos além dos mutados (ruff check, ruff format, eslint); a spec muta só mypy e prettier. Rodei os 3 como X1 a X3 e morreram; declarar na spec.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `git diff` que falha barra o envio, sem rodar ferramenta (python e node-react) | `ProntoFalhaFechado.test_git_diff_que_falha_barra_sem_rodar_ferramenta` | git sai 128 em `diff`: rc 1, zero chamadas | passou no head; falha na base |
| Nome com `-` no início chega como caminho (`./--write.py`, `./--write`) | `ProntoFalhaFechado.test_nome_com_hifen_no_inicio_chega_como_caminho` | nome igual a opção da ferramenta | passou no head; falha na base |
| Só-mudados da python com `./` | `PrePushLocalSoMudados` (5 testes) e `PrePushLocalSemDependencias` | merge-base, sem merge-base, só apagou, nada mudou | passou |
| Só-mudados da node-react (eslint nos js/ts, prettier em todos, tsc sempre) | `PrePushLocalSoMudadosNode` (4 testes) | lista vazia, só apagou, sem merge-base | passou |
| Envio real do modelo com `./` | `test_forge.PreEnvioDoModelo` | ruff chamado com `./src/p.py` | passou |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho e38e7371 --modulos test_prepush_k152.ProntoFalhaFechado,test_prepush_k152.PrePushLocalSoMudadosNode,test_prepush_k152.PrePushLocalSoMudados,test_prepush_k152.PrePushLocalSemDependencias,test_forge.PreEnvioDoModelo` (log `/root/.forge-contrib/wt/_qa-vermelho-1114-v048-pronto-falha-fechado.log`): `vermelho: base=e38e7371b5ff head=e64c40c9ec35`; revertidos à base: changelog, os dois `pronto.md`; `contagem: não prova (passa na base)=23; prova (asserção)=11; prova (exceção)=1`. As 11 falhas na base conferem com o brief; os 23 que passam na base são comportamento já existente (lista vazia, só apagou) guardado pelos mutantes M5 a M8.
- Mutantes do pedido: `bin/forge-mutante --processos 4 tests/mutantes/v048-pronto-falha-fechado.json` (rc 0, `rev=e64c40c9ec35`): M1 a M8 morreram.
- Mutantes do #1106 (regressão): `bin/forge-mutante --processos 4 tests/mutantes/v048-prepush-local-so-o-que-mudou.json` (rc 0, `rev=e64c40c9ec35`): M1 a M5 morreram.
- Mutantes meus, fora da spec (commit local descartado, nada enviado): X1 (ruff check sem `--line-prefix`), X2 (ruff format sem), X3 (eslint sem) morreram, todos pelo teste do hífen. Isso confere o A1.
- `bin/forge-mutante --cobertura --base e38e7371`: sem condição Python mudada listada (o diff não toca código Python de produção).
- Suíte inteira: não rodada aqui; vale o CI do mesmo sha.
- Logs: `/root/.forge-contrib/wt/_qa-mut-1114-v048-pronto-falha-fechado-novos.log`, `..-1106.log`.

- ci: e64c40c9ec357c16379dd1d4af85f39a7ef79ce5 verde
