---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hook-releitura-aspas
commit: 6ec29155d46563d146f3f19d1648a3cb85ec3de3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 releitura das aspas literais (PR 1441, E1.1871)

- ci: 6ec29155d46563d146f3f19d1648a3cb85ec3de3 verde

Escopo: o diff do pedido (`hooks/conformidade.py`: `aspas_de_fora_literais` e a segunda leitura na palavra com `'`; `tests/test_hook_releitura_aspas.py`; specs `tests/mutantes/v049-hook-releitura-aspas*.json`). O resto do diff contra a base veio dos merges da develop (PRs 1438, 1443, 1444) e é de outros pareceres. `gh pr view 1441 --json headRefOid` = 6ec29155: sem código depois dele.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| N1/A2: `"'$(P)'"` não esconde a substituição (S1 a S4, atribuição, palavra colada) | `ReleituraAspas.test_aspas_simples_literais_nao_escondem_a_substituicao` | fim do `$(…)` de antes (`)` entre aspas, após `\`, `(` de dentro, heredoc) | passou (vermelho na base: falha de asserção) |
| O que se recusa é o que o bash executa (oráculo, sentinela) | `test_oraculo_o_bash_roda_o_que_se_escondia` | recusa de texto inofensivo | passou |
| Legítimos seguem livres e a sentinela não roda | `test_legitimos_seguem_livres_e_a_sentinela_nao_roda` | falso positivo | passou (guarda de regressão, passa na base) |
| Os 32 ataques já recusados seguem recusados (A1 a A35 menos A2, A25, A26) | `test_os_32_ataques_recusados_hoje_seguem_recusados` | regressão do modelo de ameaças | passou (guarda de regressão, passa na base) |
| Troca das aspas de fora, ramo a ramo | `TrocaDasAspasDeFora` (9 testes) | aspa de dentro, `\`, profundidade de `(`, `$` entre aspas simples, último caractere | passou (vermelho na base: API ausente) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 506a8c8849879deaa98415c6388fe250d2ea15c9 --modulos test_hook_releitura_aspas`:

```
vermelho: base=506a8c884987 head=6ec29155d465 módulos=test_hook_releitura_aspas (restrito por --modulos)
...ReleituraAspas.test_aspas_simples_literais_nao_escondem_a_substituicao · H=ok · B=falha · prova (asserção)
...ReleituraAspas.test_legitimos_seguem_livres_e_a_sentinela_nao_roda · H=ok · B=ok · não prova (passa na base)
...ReleituraAspas.test_oraculo_o_bash_roda_o_que_se_escondia · H=ok · B=ok · não prova (passa na base)
...ReleituraAspas.test_os_32_ataques_recusados_hoje_seguem_recusados · H=ok · B=ok · não prova (passa na base)
...TrocaDasAspasDeFora (9 testes) · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=3; prova (asserção)=1; prova (API ausente)=9
```

Os 3 que passam na base são guardas de regressão declaradas (legítimos e os 32 ataques já recusados), não testes de correção; a correção tem 10 testes que provam.

## Mutação
`bin/forge-mutante tests/mutantes/v049-hook-releitura-aspas.json tests/mutantes/v049-hook-releitura-aspas-2.json`, rc=0: RA1 a RA24 `morreu` (RA13 e RA15 com `(erro)`: o teste declarado dá erro sob o mutante e passa sem ele, vale como morte). Cobrem as condições de `aspas_de_fora_literais` (conformidade.py:680-698) e a chamada (2932, 2934). Nenhum sobrevivente.

## Suíte
Não rerrodei a suíte (CI do head). `gh pr checks 1441` no head 6ec29155: suíte 3.12 partes 1 a 10, bateria 3.14, instalação, passos, pareceres, verificações longas, teto de pulados e árvore já provada: pass. Pendente só `catraca (espera rótulo)`, que espera o rótulo do dono, e `bateria (espera parecer)`, que espera este parecer.

## Bugs
Nenhum.
