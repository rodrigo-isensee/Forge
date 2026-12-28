---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-controle-expected-failure
commit: 0de209bd8c4313a15e9570b2a25f949c07cfc952
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049 (E1.4226, PR 1894)

Aprovado, sem achados. O teste declarado que só dá a falha esperada sai como `sem veredito`, com aviso próprio e saída 2.

- ci: 0de209bd8c4313a15e9570b2a25f949c07cfc952 verde

afrouxamento real: não. O veredito continua contando só `ok`, `falha` e `erro`; o resultado novo `falha esperada` não conta como teste que rodou nem como morte. O controle marcado só ganha mais uma saída com código 2, antes de o mutante rodar (leitura do diff).

## Plano
Sem especificação em `docs/ux/`: a obrigação é o comportamento descrito no corpo do PR. Fontes aceitas pela E1.4226: os testes novos no head e contra o programa da base, o log do CI no head revisado e a leitura do diff e das mensagens. Não rodei a ferramenta de mutação fora desses testes.

| Fonte | O que foi feito |
|---|---|
| Head | `python3 -m unittest tests.test_forge_mutante -v -k marcado_so -k expected_failure`: 2 testes, OK |
| Base | `forge-testes --vermelho`, restrito aos 2 testes; e o teste de ponta a ponta numa cópia do head com `bin/forge-mutante` da base, para ler as falhas |
| CI | check-runs do head revisado; log do job de mutação; logs das partes da suíte |
| Leitura | diff de `bin/forge-mutante`, dos testes e da spec; mensagens dos 2 commits |

## Critério → teste → resultado
"Ponta a ponta" é o teste novo `test_expected_failure_sai_2_...`; "função" é `test_marcado_so_quando_...`.

| Caso | Teste | Fronteira protegida | O que cada fonte prova | Resultado |
|---|---|---|---|---|
| Teste marcado (sozinho, ao lado de um que passa sem marca, e em equivalente) | ponta a ponta; função | falha esperada não mata nem deixa sobreviver | Head: aviso e saída 2 nos três. Base: os três saem `controle vermelho`. CI: os mutantes declarados dessas guardas morrem. Leitura: retorna antes de aplicar a troca. | passou |
| Marcado junto de mutante morto | ponta a ponta | a morte de um não vira saída 0 | Head: saída 2, aviso e o outro `morreu`. Base: saída 2 e o outro `morreu`, mas com `controle vermelho` no lugar do aviso; o código já era 2, a mudança é o texto. Leitura: a rodada usa o maior código. | passou |
| Normal: teste sem marca | o outro mutante do caso acima; testes já existentes | veredito sem mudança | Head: `morreu`. CI: as unidades do módulo passaram. Leitura: o caminho sem marca não mudou. | passou |
| Normal: sucesso inesperado | ponta a ponta | marca em teste que passa é falha | Head: `controle vermelho`, sem o aviso. Base: não alcançado (o teste para numa asserção anterior). Leitura: o diff não toca esse registro. | passou no head |
| Declarado inexistente | função; `test_teste_inexistente_sai_2_e_nunca_morreu` (já existia) | o aviso não esconde controle vermelho | Função: lista vazia quando um declarado não tem registro e quando há `falha` ou `erro`; na base a função não existe (`erro`, API ausente). CI: o mutante dessa guarda morre e o teste existente está numa unidade verde. Sem teste de ponta a ponta do inexistente junto de um marcado; pela leitura, o erro de carga segue para `controle vermelho`. | passou; a combinação só por leitura |
| Classe mista (um passa, um marcado) | função | o teste que passa dá o veredito | Função: a classe não sai como marcada; CI: o mutante dessa guarda morre. Nenhum teste passa uma classe mista pelo programa. Pela leitura, o mutante que faz o marcado passar conta como morte, como na base; o corpo do PR declara isso. | passou na função; ponta a ponta não verificado |

## Vermelho antes do verde
`forge-testes --vermelho 7b55ce442df072f7db7e6b82c9b3e62ccc23ed94 --modulos <os dois testes>`, saída 0. O head da cópia traz, sobre o revisado, só os 2 commits de parecer.

```
vermelho: base=7b55ce442df0 head=e0bf1f3edbe5 módulos=test_forge_mutante.Veredito.test_marcado_so_quando_o_declarado_nao_tem_outro_resultado,test_forge_mutante.Execucao.test_expected_failure_sai_2_com_aviso_proprio_e_o_sucesso_inesperado_segue_falha (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-controle-expected-failure.md, docs/reviews/v049-mutante-controle-expected-failure.md, docs/security/v049-mutante-controle-expected-failure.md
mantidos no HEAD: tests/mutantes/v049-mutante-expected.json, tests/test_forge_mutante.py
tests.test_forge_mutante.Execucao.test_expected_failure_sai_2_com_aviso_proprio_e_o_sucesso_inesperado_segue_falha · H=ok · B=falha · prova (asserção)
tests.test_forge_mutante.Veredito.test_marcado_so_quando_o_declarado_nao_tem_outro_resultado · H=ok · B=erro · prova (API ausente)
contagem: prova (API ausente)=1; prova (asserção)=1
```

## CI no head revisado
- Check-runs de `0de209bd`: nenhum falho nem pendente; os pulados são os de push na develop e a cobertura informativa.
- Mutação: job 161820496706, sobre o merge de `0de209bd` em `28756934`; 9 mutantes declarados, 9 `morreu`. O hash da spec no log (`acd24a36…`) é o do arquivo em `0de209bd`.
- Suíte: as 10 partes concluídas com sucesso. O log não lista teste a teste; que os 2 novos rodaram vem das unidades do módulo nas partes, todas com OK.
- Os mutantes conferem com o diff: cada linha de guarda mudada em `bin/forge-mutante` tem ao menos um na spec `tests/mutantes/v049-mutante-expected.json` (conferência à mão).
- O log foi lido com `gh run view --job <id> --log`; o `gh api .../logs` recusou imprimir a resposta por conter sequências de terminal.

## Mensagem e corpo do PR
Batem com o diff: aviso, saída 2, mutante não rodado, sucesso inesperado mantido como falha, e os 2 testes falhando na base.

## Não verificado
- Classe mista e declarado inexistente junto de marcado, de ponta a ponta.
- Sucesso inesperado contra o programa da base.
- Suíte inteira e mutação na estação: são as do CI.

## Carga
`cpu.stat` do cgroup (sem `cpu.pressure`): início `usage_usec 34948334158`, `nr_throttled 86915`; fim `usage_usec 35394858562`, `nr_throttled 88031`. Máquina com aperto de CPU; o resultado é funcional, sem medida de tempo.
