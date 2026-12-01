---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-mapa-workflows
commit: 8a2d81c005aa224c11bdd519f11d7f99470bb88c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 (#1070, FORGE-TESTES-MAPA-WORKFLOWS, E14.789 e E14.819)

Revisado em cópia própria (`.../v048-forge-testes-mapa-workflows-qa-engineer-2`), no head 4d3ac7c9, só o diff contra a develop (`bin/forge-testes`, `tests/test_testes_tocados.py`, spec de mutantes, fragmento de changelog). Revisor, não autor.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Workflow `.yml/.yaml` roda só os testes que o leem (citam o caminho ou o nome, leitores de job, varredores de `workflows`), não a suíte inteira | `Mapa.test_workflow_roda_so_os_testes_que_o_leem` | teto de 80 módulos; workflow que ninguém cita (`diario.yml`) não leva `test_ci_workflow` | passou |
| Workflow novo sem leitor, extensão diferente de yml/yaml, ou só varredor sem leitor do nome: suíte completa (falha fechada) | `Mapa.test_workflow_novo_sem_leitor_cai_na_completa` | sem leitor; `.txt`; leitor de job ausente do repositório; só varredor | passou |
| Caminhos sem mapa seguem na completa | `Mapa.test_caminho_sem_mapa_cai_na_completa` (ci.yml saiu da lista, com razão) | `.githooks/pre-push`, `tests/catraca.py` | passou |

## Evidência
- Vermelho, `bin/forge-testes --vermelho ed37f103e228d79a6f267921e9e665acf469b72d --modulos test_testes_tocados` (rc 0): `vermelho: base=ed37f103e228 head=4d3ac7c97c07`; `tests.test_testes_tocados.Mapa.test_workflow_novo_sem_leitor_cai_na_completa · H=ok · B=falha · prova (asserção)`; `...Mapa.test_workflow_roda_so_os_testes_que_o_leem · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=210; prova (asserção)=2; pulado=1` (o pulado é `MedidaDaVagaPesada.test_conta_a_pesada_viva...`, pré-existente, fora do diff; nenhum teste cai no head).
- Mutantes, `bin/forge-mutante tests/mutantes/v048-forge-testes-mapa-workflows.json --processos 2`: M1 a M10 todos `morreu` (M1 449, M2 434, M3 449, M4 447, M5 383, M6 444, M7 449, M8 448, M9 449, M10 449); nenhum sobrevivente, nenhum sem veredito.
- Lista contra o diff: as linhas de guarda mudadas (383, 434, 444, 446 a 449) têm mutante cada; `--cobertura --base ed37f103e228d79a6f267921e9e665acf469b72d` lista as linhas como `coberta · ... declarado, não provado` (a prova é a rodada acima) e nenhuma como sem mutante.
- Revisão do mapa: `modulos_do_workflow` falha fechada com `None` quando nenhum teste cita o workflow, e o varredor sozinho não libera o plano dirigido (M10).
- A suíte inteira não foi rodada aqui (G3): vale o CI.

## Revalidação delta (volta 2, head 8a2d81c0)
Só o domínio do QA mudou desde 4d3ac7c9: `bin/forge-testes` (`LEEM_POR_SCRIPT`, E14.924: `test_validar_yaml_workflow` entra no plano de todo workflow mapeado), `tests/test_testes_tocados.py`, a spec de mutantes (M1, M3 e M7 reescritos para a nova expressão; M11 novo) e o fragmento de changelog. Cópia própria `.../v048-forge-testes-mapa-workflows-qa-engineer-3`.
- Critérios: os três da 1.ª rodada seguem passando; o plano de `ci.yml` agora afirma `test_validar_yaml_workflow` (leitor por script) e o caso de workflow novo ajusta as listas esperadas, mantendo a falha fechada quando só resta o varredor.
- Vermelho, `bin/forge-testes --vermelho ed37f103e228d79a6f267921e9e665acf469b72d --modulos test_testes_tocados` (rc 0): `vermelho: base=ed37f103e228 head=8a2d81c005aa módulos=test_testes_tocados (restrito por --modulos)`; `Mapa.test_workflow_novo_sem_leitor_cai_na_completa · H=ok · B=falha · prova (asserção)`; `Mapa.test_workflow_roda_so_os_testes_que_o_leem · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=210; prova (asserção)=2; pulado=1`; nenhum teste cai no head.
- Mutantes, `bin/forge-mutante tests/mutantes/v048-forge-testes-mapa-workflows.json --processos 2` (e de novo com `--base 4d3ac7c97c07383f0cfbf4354b0e3466cfd9586f`, mesma saída), spec 8de2cb79, rev 8a2d81c005aa: M1 (450), M2 (434), M3 (450), M4 (448), M5 (383), M6 (445), M7 (450), M8 (449), M9 (450), M10 (450) e M11 (450), todos `morreu`; nenhum sobrevivente nem sem veredito. Esta versão da ferramenta não imprime linha `base=` com `--base` (só o cabeçalho `pedido=… rev=… spec=…`).
- Lista contra o diff: a linha de guarda mudada é a 450 (retorno com `if lidos else None`), coberta por M1, M3, M7, M9, M10 e pelo M11 novo, que tira `LEEM_POR_SCRIPT` do plano e cai nos dois testes de workflow.

## CI
- ci: 8a2d81c005aa224c11bdd519f11d7f99470bb88c verde
