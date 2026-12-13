---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-aviso-limite
commit: b39ab03f43c9bc8deec02ee41087f38a4bc455ec
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 (E1.1707, PR 1424, revalidação da volta 1, delta b65d73de..b39ab03f)

- ci: b39ab03f43c9bc8deec02ee41087f38a4bc455ec verde

`gh pr checks 1424` no head: suíte 10/10, passos, pareceres, python 3.14, verificações longas, instalação, teto de pulados, catraca (conferência) e árvore já provada, todos pass; só `bateria (espera parecer)` pendente, à espera deste parecer. Depois de b39ab03f não há commit (head do PR = b39ab03f).

## Critério → teste → resultado (só o delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 (revisao-seguranca): id ou requestId que não é texto não derruba a leitura | `AvisoLimiteConta.test_id_ou_request_id_fora_de_texto_nao_derruba` | id lista, requestId objeto | passou; vermelho na base |
| A2: JSON com aninhamento de 200000 níveis é linha pulada | `test_aninhamento_fundo_nao_derruba` | profundidade máxima | passou; vermelho na base |
| A3: pasta de sessões em symlink devolve não medido | `test_uso_sem_leitura_nao_medido` (caso "pasta link") | symlink | passou; vermelho na base |
| Critérios da 1.ª rodada (79/80%, limite ausente/inválido, modo do ritmo) | os mesmos de antes | n/a | `AvisoLimiteConta` 8 testes OK no head; sem mudança de comportamento |

## Cenários e resultado real
- Testes do módulo na cópia do head: `python3 -m unittest tests.test_ritmo.AvisoLimiteConta` · 8 testes, OK.
- Vermelho: `bin/forge-testes --vermelho 2c600bd3 --modulos test_ritmo` · `vermelho: base=2c600bd32cee head=b39ab03f43c9 módulos=test_ritmo`; os 3 testes novos `H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=35; prova (asserção)=3`.
- Mutação: `bin/forge-mutante tests/mutantes/v049-ritmo-aviso-limite-3.json` recusou pela carga (`o semáforo da máquina saiu 3 ... load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`). À mão, um por vez, cada `de` aparece uma vez, só os testes declarados, arquivo restaurado depois (árvore limpa): M16 morreu rc=1, M17 morreu rc=1, M18 morreu rc=1, M19 morreu rc=1; M9 (`de` reescrito para `isinstance(ident, str)` na spec -2) morreu rc=1; controle sem mutante OK.
- Cobertura: `bin/forge-mutante --cobertura --base b65d73de...` lista as linhas 149 (M16) e 166 (M9, M18) como cobertas; a linha 163 da base (`o["message"].get("id")`) foi apagada, a guarda se reexpressa em `ident` na 166. Sem linha de guarda mudada sem mutante. As specs fora da lista do brief do autor são aceitas.
- Janela de carga: sem `cpu.pressure`; `cpu.stat` ao fim: `usage_usec 74380340725` (contador acumulado do cgroup); a carga alta barrou o `forge-mutante`, e o veredito dos testes é por asserção, sem depender de tempo.
- Acessibilidade e E2E de navegador: não se aplicam (CLI).
