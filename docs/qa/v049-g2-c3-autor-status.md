---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c3-autor-status
commit: 0827188d7f7467f5aaecfdb448057b57c8463e8b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.122, PR 1170, corte C3 do G2, M9.3)

Sem especificação de UX: os critérios vêm do brief (CA-1 a CA-5 abaixo). Diff lido: `bin/forge-check` (+21), `tests/test_forge_pareceres.py` (+64), `tests/mutantes/v049-g2-c3-autor-status.json` (7 mutantes), fragmento do changelog. Os commits seguintes só mexem em `docs/security/` e `docs/reviews/`.

- ci: 0827188d7f7467f5aaecfdb448057b57c8463e8b verde

Check-runs do `commit:` lidos por `gh api .../commits/0827188d.../check-runs`: todos `success`, fora cinco `skipped` (jobs de push na develop); suíte 10/10, instalação, verificações longas e `catraca (conferência)` verdes. Fora da leitura, como manda o brief: `bateria (pareceres)`, `bateria` e `catraca (espera rótulo)`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 autor aprovando a si mesmo cai (pr e agregado) | `PrPeloStatus.test_c11_autor_do_codigo_publica_review_nao_vale`, `Agregar.test_c11_autor_do_codigo_fica_pending` | papel do tipo entre os autores, sem conferido | passou |
| CA-2 conferido de outro texto ou de outra pasta cai | `PrPeloStatus.test_c11_conferido_com_outro_texto_ou_pasta_nao_vale` | sha256 diferente; pasta `docs/qa` para tipo review | passou |
| CA-3 mesmo status com o conferido e review de papel não autor passam | mesmo `test_c11_autor_do_codigo_publica_review_nao_vale` (trechos legítimos) e os testes antigos com `autoria(self, "forge:dev")` | conferido íntegro; autor fora do papel | passou |
| CA-4 sem pedido ou sem autor lido: falha fechada | `PrPeloStatus.test_c11_sem_autores_legiveis_falha_fechada` | pedido ausente; selo do brief adulterado | passou |
| CA-5 parecer agregar herda e fica pending | `Agregar.test_c11_autor_do_codigo_fica_pending` | `pending` com 1 exigido sem valer | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 37d3e976 --modulos test_forge_pareceres`, rc=0:

```
vermelho: base=37d3e9768bbc head=0827188d74f... módulos=test_forge_pareceres (restrito por --modulos)
tests.test_forge_pareceres.Agregar.test_c11_autor_do_codigo_fica_pending · H=ok · B=falha · prova (asserção)
tests.test_forge_pareceres.PrPeloStatus.test_c11_autor_do_codigo_publica_review_nao_vale · H=ok · B=falha · prova (asserção)
tests.test_forge_pareceres.PrPeloStatus.test_c11_conferido_com_outro_texto_ou_pasta_nao_vale · H=ok · B=falha · prova (asserção)
tests.test_forge_pareceres.PrPeloStatus.test_c11_sem_autores_legiveis_falha_fechada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=159; prova (asserção)=4
```

Os 4 testes novos caem na base e passam no head. Nenhum dos 159 antigos cai no head.

## Mutantes
Conferência contra o diff: as cinco condições de guarda do diff (`not motivo and not status_do_conferido`, `texto is None`, `autores and ... not in autores`, `startswith(pasta)`, `== sha256`) têm mutante (M1, M2, M3 a M5, M6, M7). Sem guarda mudada sem mutante. Carga 4,26 na hora da rodada (abaixo de 8). `bin/forge-mutante tests/mutantes/v049-g2-c3-autor-status.json`, rc=0:

```
forge-mutante: pedido=v049 rev=0827188d7f74 spec=8fb67d3b11cbdc9fed7eda5d6566fad9009855e082dfb7bd5e9b4e3a1ef8d610
C3-M1 · morreu · bin/forge-check:2359
C3-M2 · morreu · bin/forge-check:2371
C3-M3 · morreu · bin/forge-check:2374
C3-M4 · morreu · bin/forge-check:2374
C3-M5 · morreu · bin/forge-check:2374
C3-M6 · morreu · bin/forge-check:2378
C3-M7 · morreu · bin/forge-check:2379
```

Sem sobrevivente.

## Cenários e resultado real
- Autor com status íntegro sem `parecer conferido`: reprova com `autor:`. Passou.
- Mesmo status com o conferido do texto certo: passa. Passou.
- Papel não autor: passa sem conferido. Passou.
- Conferido de outro texto, ou de arquivo em outra pasta: reprova. Passou.
- Sem pedido, ou brief de código com selo que não confere: só o conferido vale. Passou.
- Agregado: o status do autor sem conferido deixa `pending`, mensagem `autor:` no erro. Passou.
- Não rodei a suíte inteira (ordem do dono); vale o CI do head.

Nota de escopo: o ponto de `ultimos_do_historico` com `parecer conferido` que é merge (lado trazido entra no mapa) já foi pesado pela segurança como herança do E50.6, fora do delta; não o reabro.
