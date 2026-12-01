---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-caixa-decisoes
commit: f083eaa62205d420246f093d4651afa9012580c3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 caixa única das decisões (PR 1098, E14.1032)

Escopo: só o diff contra a develop (base e71f97bac38db11ea90f45a31ee8fce46cc3b32e). Obrigação: M2-CAIXA-DECISOES (diretriz 29).

- ci: f083eaa62205d420246f093d4651afa9012580c3 verde

`gh pr checks 1098` no head: tudo verde fora `catraca` e `catraca (espera rótulo)` (esperam o rótulo do dono, excluídos pelo PARECER-LE-O-CI); o run da bateria é do sha do head.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| lista por peso e da mais antiga, com `--raiz-pedidos` vencendo a raiz do projeto | CaixaDeDecisoes.test_lista_as_abertas_do_raiz_pedidos_por_peso | pergunta respondida fora; pedido do projeto fora | passou |
| sem pendência, linha única | CaixaDeDecisoes.test_sem_pendencia_uma_linha | vazio | passou |
| pasta de pedidos por link sai rc 1 | CaixaDeDecisoes.test_pasta_de_pedidos_por_link_sai_com_rc_1 | link simbólico | passou |
| `status` segue igual (refator `raiz_dos_pedidos`) | M22, M23, M24 da v0481-s1-status-3 | raiz explícita e busca das raízes | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho e71f97bac38db11ea90f45a31ee8fce46cc3b32e --modulos tests.test_forge_dono.CaixaDeDecisoes`
```
vermelho: base=e71f97bac38d head=f083eaa62205 módulos=test_forge_dono.CaixaDeDecisoes (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_dono.py, changelog.d/v048-caixa-decisoes.md
tests.test_forge_dono.CaixaDeDecisoes.test_lista_as_abertas_do_raiz_pedidos_por_peso · H=ok · B=falha · prova (asserção)
tests.test_forge_dono.CaixaDeDecisoes.test_pasta_de_pedidos_por_link_sai_com_rc_1 · H=ok · B=falha · prova (asserção)
tests.test_forge_dono.CaixaDeDecisoes.test_sem_pendencia_uma_linha · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=3
```

## Mutantes
`bin/forge-mutante tests/mutantes/v048-caixa-decisoes.json`: M1, M2, M3 morreram (bin/forge-check:12121, 2659, 12123).
`bin/forge-mutante tests/mutantes/v0481-s1-status-3.json`: M19 a M24 morreram; M22 (2659) e M23 (2661) com o `de`/`para` alinhado ao código movido.
`bin/forge-mutante --cobertura --base e71f97bac38db11ea90f45a31ee8fce46cc3b32e`:
```
base=e71f97bac38db11ea90f45a31ee8fce46cc3b32e mb=e71f97bac38db11ea90f45a31ee8fce46cc3b32e rev=f083eaa62205d420246f093d4651afa9012580c3
spec editada · tests/mutantes/v0481-s1-status-3.json
coberta · bin/forge-check:12121 · tests/mutantes/v048-caixa-decisoes.json:M1 · declarado, não provado
```
A cobertura lista só a condição `if a.cmd == "decisoes" and a.abertas:`, coberta por M1 (morreu na rodada acima); sem guarda mudada sem mutante.
