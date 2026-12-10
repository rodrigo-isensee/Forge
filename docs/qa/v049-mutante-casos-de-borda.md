---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-casos-de-borda
commit: 5d84dbe2735aa48b502e412e1b7e53cfd145090b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 mutante-casos-de-borda (PR 1269, E1.657)

- ci: 5d84dbe2735aa48b502e412e1b7e53cfd145090b verde

## Achados
- A1 (recomendado) tests/test_forge_mutante.py:1 · 1ª rodada do vermelho no mesmo head saiu com falhas no HEAD (falha da entrega=18, regressão=7); a 2ª, idêntica, saiu limpa (rc=0). Causa não isolada: possível instabilidade por carga; vale vigiar

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Parecer solto (.md não rastreado) em docs/reviews, docs/qa e docs/security não para a rodada (I-289) | `ArvoreQueMuda.test_parecer_solto_nas_tres_pastas_nao_para_a_rodada` | as três pastas | passou; vermelho: H=ok, B=falha |
| Código .py em docs/reviews, atalho simbólico em docs/qa para bin/, nome com `../` e subpasta seguem parando a rodada (rc 2, linha listada) | `ArvoreQueMuda.test_nao_rastreado_fora_do_parecer_ainda_para_a_rodada` (7 subTests) | extensão, atalho, travessia, subpasta, tests/, bin/ | passou no CI; no vermelho passa na base (a base já parava tudo) |
| Spec do pedido confere com a fonte | `ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` | n/a | passou; vermelho: H=ok, B=falha |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_forge_mutante`, rc=0, 2ª rodada):
```
vermelho: base=d7841adcf39c head=5d84dbe2735a módulos=test_forge_mutante (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-casos-de-borda.md
tests.test_forge_mutante.ArvoreQueMuda.test_parecer_solto_nas_tres_pastas_nao_para_a_rodada · H=ok · B=falha · prova (asserção)
tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes · H=ok · B=falha · prova (asserção)
```
O teste do parecer solto cai na base (develop) e passa no head. O teste dos ataques passa na base por desenho: guarda de não regressão, o ataque nunca abriu brecha. A 1ª rodada do mesmo comando terminou com "há teste que falha no HEAD" (A1); só vi o rodapé, pois o tail cortou o resto.

Ataques por leitura do diff: `PARECER_SOLTO` (regex `[^/"\\]+\.md`, `fullmatch`) recusa `.py`, subpasta e `../`; `parecer_solto` compara o `realpath` com a raiz e recusa o atalho simbólico (o teste cria o atalho de docs/qa/v049.md para bin/alvo). Nenhuma brecha achada.

Mutantes (só leitura; mutação local fora do brief, os mutantes rodam no CI diário). `bin/forge-mutante --cobertura --base d7841adc` (rc=0): M1 (linha 1086), M2 (1089), M3 (1094) cobertas, sem condição do diff sem mutante. Por leitura, cada mutante cai no teste declarado: M1 e M2 deixam passar `tests/test_novo.py` e o atalho (esperado rc 2, vira 0); M3 reabre a rodada para o parecer solto; M4 (`.+`) deixa passar `v049.py`. Não executados: sobrevivência não provada nem refutada aqui.

Suíte inteira não rodada, só o módulo afetado.
