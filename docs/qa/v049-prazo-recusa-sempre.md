---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-prazo-recusa-sempre
commit: fac63266fe52e2f9a4cec9c3da13ac1e60a0b54b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-28
---
# QA: v049 E1.4349 (conserto E1.4311, PR 1922)

Na sessão do Forge, o prazo vencido da trava recusa toda linha antes da ferramenta. Nada que era recusado passou a passar.

afrouxamento real: não. A condição em `hooks/_comum.py` só perdeu um termo que restringia a recusa; o conjunto recusado só cresce. Sem prazo vencido, 80 comparações entre base e head deram o mesmo código e a mesma saída de erro.

- ci: fac63266fe52e2f9a4cec9c3da13ac1e60a0b54b verde

## Achados

- A1 (recomendado) tests/test_hooks.py:4489 · o nome `test_sessao_do_forge_recusa_so_a_linha_marcada` contradiz o que o teste agora afirma (a linha sem marcador também é recusada); renomear junto com as specs de mutantes que o citam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.4349: prazo vencido, sessão do Forge (crítica, leitura, sem marcador calculado) | CT-01, CT-02 | antes e depois da ferramenta | passou |
| E1.4349: prazo vencido, sessão vigiada e de projeto | CT-02 | cwd em projeto com raiz no Forge ou solta; raiz em projeto | passou |
| E1.4349: sem prazo vencido nada muda | CT-03 | leitura, crítica, push de branch de trabalho | passou |
| E1.4349: afrouxamento | CT-02, CT-03 | base contra head | nenhum |

## Cenários e resultado real

- CT-01, testes do diff: `python3 -m unittest tests.test_hooks.PrazoVencidoNaSessaoDoForge` → `Ran 11 tests in 40.205s`, `OK`. A fixture nova `vigia-prazo-forge-leitura-bloqueia` roda à parte: `head rodados 1 falhas 0 erros 0`.
- CT-02, matriz de prazo vencido forçado (3 tipos de linha, 4 sessões dentro do escopo e 1 fora, antes e depois da ferramenta; 30 células na base e no head). No head, antes da ferramenta: Forge, vigiada e projeto recusam os 3 tipos; fora deles libera. Depois da ferramenta, nunca recusa. Contra a base, mudou só a célula prevista pelo conserto, no sentido de recusar. O caso sem marcador calculado foi forçado no próprio cálculo do marcador.
- CT-03, sem prazo vencido: `conformidade` e `parecer`, 5 sessões, 8 linhas → `comparados 80 diferentes 0`. Na sessão do Forge, leitura e push de branch de trabalho saem 0; push na `main`, `--force` e `--no-verify` saem 2.

## Vermelho antes do verde

Feito à mão, porque o `forge-testes --vermelho` só recorta por módulo e o brief limita a carga às classes e casos do diff: os testes do head contra os `hooks/` da base `e1f7809d9d24a7a6d1479ca8fee28b936e2d2735`, extraídos fora da árvore.

```
6 testes criados ou mudados pelo diff: rodados 6 falhas 13 erros 0 (falhas por asserção, nos subcasos)
fixture nova: base rodados 1 falhas 1 erros 0
```

Os testes de "depois da ferramenta" e de "linhas comuns" passam também na base: são guardas de não regressão, não prova do conserto.

## Mutantes e CI

Pelo brief, a rodada de mutação é a do CI. No head `fac63266fe52e2f9a4cec9c3da13ac1e60a0b54b`: `mutação (specs do diff) (tests/mutantes/v049-prazo-recusa-sempre.json)` pass e `mutação (specs do diff) (tests/mutantes/v0481-prazo-forge.json)` pass; suíte nas 10 partes pass. As duas linhas de guarda do conserto têm mutante declarado.

## Janela de carga

`cpu.stat` do cgroup, início e fim das rodadas locais: `usage_usec` 164244508635 → 166131684019; `nr_throttled` 409739 → 414457; `throttled_usec` 299494309820 → 303517848774. Máquina carregada; nenhum teste falhou no head.
