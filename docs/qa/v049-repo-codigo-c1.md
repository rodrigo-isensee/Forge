---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-repo-codigo-c1
commit: d2f05a7ae08bf40bde28328ff1d197ef9a1581c0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (parecer delta com o código em outro repositório, PR 1533, E1.2375)

Primeira rodada, passada única (`R-QA`), head d2f05a7a, base e2259c84. Diff: `bin/forge-check` (30 linhas: `repo_de_codigo`, `--repo`, ligação no `parecer_delta`), `tests/test_parecer_delta.py` (8 testes novos), a spec de mutantes e o fragmento de changelog. O `gh pr view 1533` confirma o head igual ao Revisar-sha.

- ci: d2f05a7ae08bf40bde28328ff1d197ef9a1581c0 verde

CI do head (`gh pr checks 1533`): as 10 partes da suíte (python 3.12), teto de pulados, `bateria (python 3.14)`, passos, pareceres, verificações longas, instalação, mutação (lista e specs do diff), árvore já provada e conferência da catraca, todos `pass`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, os que esperam o parecer e o rótulo. Não rodei a suíte inteira.

Contagem: 0 críticos, 0 altos, 0 médios, 0 baixos.

## Vermelho antes do verde (rodado por mim)
`bin/forge-testes --vermelho e2259c84f9272d2204880d04967a2d42865912c1 --modulos tests.test_parecer_delta`:
```
vermelho: base=e2259c84f927 head=d2f05a7ae08b módulos=test_parecer_delta (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-repo-codigo-c1.md
mantidos no HEAD: tests/mutantes/v049-repo-codigo-c1.json, tests/test_parecer_delta.py
...test_declaracao_do_pedido_le_o_delta_no_repositorio_de_codigo · H=ok · B=falha · prova (asserção)
...test_declaracao_que_nao_e_git_sai_com_rc_3 · H=ok · B=falha · prova (asserção)
...test_repo_le_o_delta_no_repositorio_de_codigo · H=ok · B=falha · prova (asserção)
...test_repo_que_nao_e_git_sai_com_rc_3 · H=ok · B=falha · prova (asserção)
...test_repo_vence_a_declaracao · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=7; prova (asserção)=5
```
Os 5 testes de comportamento novo caem na base (o "commit não existe" de antes). Os 3 "nada muda" novos (sem `--repo` nem declaração, pedido ausente, pedido fora de `docs/pedidos/`) passam na base de propósito: guardam o que não pode mudar; o terceiro e o segundo são mortos pelos mutantes abaixo.

## Mutantes das guardas
`bin/forge-mutante --cobertura --base e2259c84f9272d2204880d04967a2d42865912c1` lista as 3 condições mudadas (bin/forge-check:4994, 4998 e 5030) como cobertas pela spec do pedido ("declarado, não provado", que a rodada abaixo prova): nenhuma linha de guarda sem mutante. A 1.ª tentativa de `bin/forge-mutante tests/mutantes/v049-repo-codigo-c1.json` recusou por carga (rc=2, "acima do teto"), sem contornar; na 2.ª, com folga (load1/nproc 0.00), a rodada seguiu:
```
forge-mutante: pedido=v049-repo-codigo-c1 rev=d2f05a7ae08b spec=d7b2c56055ea791f2e495f36e696aa71f50e0027f88379a7f82021cd9e16139e
morreu · bin/forge-check:4991 (o except do pedido fora de docs/pedidos)
morreu · bin/forge-check:4994 (arquivo do pedido ausente)
morreu · bin/forge-check:4997 (a recusa sai com o rc dela)
morreu · bin/forge-check:4998 (raiz do código só com declaração ou --repo)
morreu · bin/forge-check:5030 (para na recusa do repositório)
morreu · bin/forge-check:5029 (commits, diff e branch lidos no repositório de código)
morreu · bin/forge-check:13564 (o --repo chega ao delta)
morreu · bin/forge-check:4994 (pedido fora, sem is_file em None)
rc=0
```
Oito de oito mortos, nenhum sobrevivente. O job `mutação (specs do diff)` do CI do mesmo sha também passou.

## Limite da dispensa de testes no modo de dois repositórios (provado)
Com o código em outro repositório, `parecer_delta` troca a `raiz` pela do código antes de `testes_do_qa`, que procura `docs/qa/` nessa raiz. Os pareceres moram na `--raiz`, então o QA aprovado não é achado e nenhum teste do QA é dispensado. Reproduzi com o mesmo cenário (review no commit A, QA aprovado no commit T só de teste, T = HEAD):
- um repositório só: `dispensado: "tests/test_novo.py" (teste do QA aprovado em ...)`, `revalida: não`;
- dois repositórios (`--repo`): `no dominio: "tests/test_novo.py"` com o diff, `revalida: sim (desatualizado: tests/test_novo.py mudou depois do parecer; ...)`.
Falha para o lado seguro (o review relê um teste a mais, nunca deixa de reler), é o limite que o autor registrou no histórico do pedido, e não bloqueia. Mas nenhum teste o fixa nem o texto do changelog o diz (A1).

## Critério → teste → resultado
| Critério (E1.2372) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `parecer delta` lê commits, diff e branch no `--repo` | `RepositorioDeCodigo.test_repo_le_o_delta_no_repositorio_de_codigo` | `--repo` apontando para subpasta do repositório (raiz do git) | passou, vermelho na base |
| Sem `--repo`, lê a linha `Repositório de código:` do pedido | `test_declaracao_do_pedido_le_o_delta_no_repositorio_de_codigo` | declaração em linha própria | passou, vermelho na base |
| `--repo` vence a linha | `test_repo_vence_a_declaracao` | declaração inválida ignorada | passou, vermelho na base |
| Caminho que não é repositório git sai com rc 3 | `test_repo_que_nao_e_git_sai_com_rc_3`, `test_declaracao_que_nao_e_git_sai_com_rc_3` | pasta comum, nos dois caminhos | passou, vermelho na base |
| Sem declaração nem `--repo`, nada muda | `test_sem_repo_nem_declaracao_nada_muda`, `DocumentoDeDevops.*` (4, já existentes) | sem pedido gravado | passou |
| Pedido ausente ou fora de `docs/pedidos/`: sem declaração, sem traceback | `test_pedido_ausente_nada_muda`, `test_pedido_fora_de_docs_pedidos_nada_muda` | `pedido:` com `../` | passou |
| `proximo` e `entrega` | n/a | fora deste PR (cortes próprios, E1.2372 em parte) | n/a |

Janela de carga (cgroup, `cpu.stat`, sem `cpu.pressure`): início `usage_usec 277426107453`, fim `usage_usec 277594649160`; rodada curta (vermelho de 12 s e mutantes), sem E2E nem velocidade.

## Achados
- A1 (recomendado) bin/forge-check:5043 · No modo de dois repositórios `testes_do_qa` lê `docs/qa/` da raiz do código e não acha o QA: a dispensa de testes some e o review relê o teste do QA. Seguro, mas sem teste que o fixe nem linha no changelog; registrar ou ligar a dispensa à `--raiz` dos pareceres.
