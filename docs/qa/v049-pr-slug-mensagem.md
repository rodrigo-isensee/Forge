---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pr-slug-mensagem
commit: b34935bec429e62c1891909f73faad3635f6c47a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (E1.2366, PR 1532, FORGE-CHECK-PR-SLUG-SEM-PARECER)

Escopo: diff `4f67ac18..b34935be`, 9 linhas de código em `bin/forge-check` (ajuda do argumento `pedido` e dica na linha "sem parecer") e `bin/forge-testes` (mapa `FORGE_CHECK`), mais o teste `tests/test_forge_check_pr_slug.py`, a spec de mutantes e o fragmento do changelog. O commit seguinte (`8249b4d2`) só soma o parecer de review.

- ci: b34935bec429e62c1891909f73faad3635f6c47a verde
`gh pr checks 1532`: suíte 1/10 a 10/10, instalação, mutação (lista e specs do diff), verificações longas, passos, pareceres, teto de pulados e árvore já provada verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Critério → teste → resultado
O pedido não traz `CA-n` para este item; a obrigação é a E1.2362 (regra `FORGE-CHECK-PR-SLUG-SEM-PARECER`).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A ajuda diz que o argumento é o id do pedido | `test_ajuda_diz_que_o_argumento_e_o_id_do_pedido` | n/a | passou; cai na base |
| Nome de arquivo de parecer: a linha "sem parecer" aponta o `pedido:` do frontmatter, rc 1 | `test_nome_do_arquivo_de_parecer_aponta_o_pedido_do_frontmatter` | nome igual ao stem do arquivo | passou; cai na base |
| Id certo não traz dica nem "sem parecer" | `test_id_certo_nao_traz_a_dica` | id correto | passou |
| Nome sem arquivo: mensagem de hoje, sem dica | `test_nome_sem_arquivo_mantem_a_mensagem_de_hoje` | nome sem arquivo | passou |
| Arquivo sem `pedido:` ou sem frontmatter: sem dica e sem Traceback | `test_arquivo_sem_pedido_ou_sem_frontmatter_nao_traz_a_dica` | frontmatter ausente, campo vazio | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 4f67ac18c627eedc8b7eae76841869d6f61a839f --modulos test_forge_check_pr_slug`, rc 0:

```
vermelho: base=4f67ac18c627 head=8249b4d247dc módulos=test_forge_check_pr_slug (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v049-pr-slug-mensagem.md, docs/reviews/v049-pr-slug-mensagem.md
mantidos no HEAD: tests/mutantes/v049-pr-slug-mensagem.json, tests/test_forge_check_pr_slug.py
test_ajuda_diz_que_o_argumento_e_o_id_do_pedido · H=ok · B=falha · prova (asserção)
test_arquivo_sem_pedido_ou_sem_frontmatter_nao_traz_a_dica · H=ok · B=ok · não prova (passa na base)
test_id_certo_nao_traz_a_dica · H=ok · B=ok · não prova (passa na base)
test_nome_do_arquivo_de_parecer_aponta_o_pedido_do_frontmatter · H=ok · B=falha · prova (asserção)
test_nome_sem_arquivo_mantem_a_mensagem_de_hoje · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=3; prova (asserção)=2
```

Os dois testes que provam são os de comportamento novo (ajuda e dica). Os três que passam na base são de não regressão (rc 1 e mensagem de hoje preservados, sem dica fora do caso), o que a E1.2362 pede ("rc e conferência inalterados"); cada um guarda uma fronteira distinta; os mutantes da spec derrubam os de nome sem arquivo e de arquivo sem `pedido:` (abaixo).

## Mutação
- `bin/forge-mutante --cobertura --base 4f67ac18...`: `coberta · bin/forge-check:2379 · três mutantes da spec · declarado, não provado`; a linha 2383 não é condição, e a spec traz o mutante de remoção dela. Nenhuma linha de guarda mudada sem mutante.
- `bin/forge-mutante tests/mutantes/v049-pr-slug-mensagem.json` à mão: recusado duas vezes pela trava de carga (`semáforo da máquina saiu 3 ... load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`, rc 2), sem contornar. Vale o job do CI `mutação (specs do diff) (tests/mutantes/v049-pr-slug-mensagem.json)`, `pass` no head (`gh pr checks 1532`). Conferi a spec contra o diff: 4 mutantes (inversão do `==`, remoção da dica, `campos is not None` e `campos.get("pedido")` trocados por `True`), cada um com teste que deve cair, nenhum equivalente declarado.
- Carga: `/sys/fs/cgroup/cpu.pressure` não existe neste cgroup; a janela fica no `cpu.stat` (usage_usec 265501606977 no fim), sem rodada de velocidade ou E2E que dependa dela.

## Bordas conferidas pela leitura do diff
- A dica passa por `nome_seguro`, então um `pedido:` com caractere de controle não injeta linha na saída.
- `dica` é reiniciada a cada tipo (`achados, dica = [], ""` dentro do laço), sem vazar de review para QA ou segurança.
- A dica só se soma ao `motivo` de um `ausente` que já saía: rc e conferência intactos (teste com rc 1 nos dois lados).
- `bin/forge-testes`: a inclusão em `FORGE_CHECK` é exigida por `tests.test_testes_tocados.MapaDoForgeCheck`; sem achado.
