---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-repo-codigo-c1
commit: 04269e5c040591e68a6f17c9e86bd6bf03c71946
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (parecer delta com o código em outro repositório, PR 1533, revalidação E1.2431)

Revalidação só do delta da volta E1.2380 (commit 04269e5c, sobre o merge da develop b0f3e443, que fica fora). Diff: `bin/forge-check` (27 linhas: `docs` da --raiz, `dois`, `buscar`, `except ValueError`), `tests/test_parecer_delta.py` (+5 testes na classe `DoisRepositorios`), as specs `v049-repo-codigo-c1-2` e `-3` (novas) e as 4 realinhadas (`v047-forge-check-fc2-2`, `v0479-meta85-forge-check-5`, `-6`, `-7`), o fragmento de changelog. O head do PR avançou depois só com `docs/reviews/` (e9e921bb) e `docs/security/` (b2ecdae5).

- ci: 04269e5c040591e68a6f17c9e86bd6bf03c71946 verde via e9e921bb43930e68da7412861ad54d13a2b49bb8

O run do 04269e5c foi substituído pelo do descendente e9e921bb, cujo diff contra ele é só `docs/reviews/v049-repo-codigo-c1.md` (G3.7). Run 49667519828 do e9e921bb, `completed success`: as 10 partes da suíte, `teto de pulados (python 3.12)`, `bateria (python 3.14)`, passos, pareceres, verificações longas, instalação, árvore já provada, mutação (lista das specs) e as 7 `mutação (specs do diff)`, todas `pass`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, os que esperam parecer e rótulo. O run seguinte (b2ecdae5, só parecer de segurança) estava na fila e não entra. Não rodei a suíte inteira.

Contagem: 0 críticos, 0 altos, 0 médios, 0 baixos.

## A1 da 1.ª rodada (fixado)
O limite "dois repositórios não dispensam teste do QA" agora tem teste (`DoisRepositorios.test_qa_do_repositorio_de_codigo_nao_dispensa_teste`: QA forjado no repositório do código, o teste continua em `no dominio`, sem `dispensado:`), mutante (RCC12 e RCC18) e linha no changelog ("nenhum teste do QA é dispensado ... falha fechada"). A1 fechado.

## Vermelho antes do verde (rodado por mim)
`bin/forge-testes --vermelho b0f3e443 --modulos tests.test_parecer_delta` (base = pai do 04269e5c):
```
vermelho: base=b0f3e44310fa head=e9e921bb4393 módulos=test_parecer_delta (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-repo-codigo-c1.md, docs/reviews/v049-repo-codigo-c1.md
tests.test_parecer_delta.DoisRepositorios.test_aceite_da_raiz_dos_documentos_vale · H=ok · B=falha · prova (asserção)
tests.test_parecer_delta.DoisRepositorios.test_aceite_do_repositorio_de_codigo_nao_vale · H=ok · B=falha · prova (asserção)
tests.test_parecer_delta.DoisRepositorios.test_base_nao_e_buscada_com_a_config_do_codigo · H=ok · B=falha · prova (asserção)
tests.test_parecer_delta.DoisRepositorios.test_byte_nulo_na_declaracao_sai_com_rc_3 · H=ok · B=falha · prova (asserção)
tests.test_parecer_delta.DoisRepositorios.test_qa_do_repositorio_de_codigo_nao_dispensa_teste · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=12; prova (asserção)=5
```
Os 5 testes novos caem na base e passam no head. Os 12 que passam na base são os da 1.ª rodada (já provados lá) e os 4 de `DocumentoDeDevops`.

## Mutantes (o job do CI vale como prova, por carga alta)
`bin/forge-mutante --cobertura --base b0f3e443` lista as 9 condições mudadas (bin/forge-check:2527, 2528, 4672, 5040, 5052, 5053, 5054, 5079, 5100) todas `coberta`, nenhuma sem mutante. As specs `-2` (RCC9 a RCC16) e `-3` (RCC17 a RCC19) mapeiam cada uma delas a testes que as derrubam, e as 4 specs realinhadas só trocaram o trecho `de` para a linha nova. No CI do e9e921bb passaram, todos `success`: `mutação (specs do diff)` de `v049-repo-codigo-c1`, `-2`, `-3`, `v047-forge-check-fc2-2`, `v0479-meta85-forge-check-5`, `-6` e `-7`, e `mutação (lista das specs)`. Isso equivale a nenhum sobrevivente. Não rerrodei os mutantes à mão.

## Critério → teste → resultado (delta E1.2380)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do QA: dois repositórios não dispensam teste | `test_qa_do_repositorio_de_codigo_nao_dispensa_teste` | QA aprovado só no repositório do código | passou, vermelho na base |
| S2 da segurança: aceite só da --raiz dos documentos | `test_aceite_do_repositorio_de_codigo_nao_vale`, `test_aceite_da_raiz_dos_documentos_vale` | aceite forjado no código x aceite legítimo | passaram, vermelho na base |
| S3: a base não é buscada com a config do código | `test_base_nao_e_buscada_com_a_config_do_codigo` | `uploadpack` do código não executa (marca ausente) | passou, vermelho na base |
| A3: byte nulo na declaração, rc 3 sem traceback | `test_byte_nulo_na_declaracao_sai_com_rc_3` | `\0` no caminho | passou, vermelho na base |
| Um repositório só: nada muda | `RepositorioDeCodigo.*`, `DocumentoDeDevops.*`, `test_volta_por_delta` e `test_meta85_revalida` (suíte do CI) | sem `--repo` nem declaração | passaram no CI |

Janela de carga (cgroup, `cpu.stat`, sem `cpu.pressure`): início `usage_usec 318854039215`, `throttled_usec 42580139596`; fim `usage_usec 319106417810`, `throttled_usec 42608131856`. Rodada curta (vermelho de 27 s), sem E2E nem velocidade; carga alta, por isso a mutação vem do job do CI.
