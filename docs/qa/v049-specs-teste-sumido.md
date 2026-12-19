---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-specs-teste-sumido
commit: 70bc4fdcf8bf03a24cf4b2e0e12999b4c114a51a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 (PR 1595, E1.2869)

- ci: 70bc4fdcf8bf03a24cf4b2e0e12999b4c114a51a verde

Comentário: `gh pr checks 1595` no head 70bc4fdc: suíte 1/10 a 10/10, passos, pareceres, instalação, teto de pulados, árvore já provada, catraca e a conferência dela, e os três jobs `mutação (specs do diff)` (heredoc-rapido 8m11s, heredoc-rapido-p2 11m59s, v047-ambiente-sobrevive-1 28s) estão `pass`; o run 50394606876 é do mesmo sha. Os `skipping` são de push na develop.

afrouxamento real: não

## Escopo e diff (1.ª rodada: tudo)
Diff inteiro contra a develop (base 573b5309): 4 arquivos, nenhum código de produção: três specs em `tests/mutantes/` (heredoc-rapido, heredoc-rapido-p2, v047-ambiente-sobrevive-1) e o fragmento `changelog.d/v049-specs-teste-sumido.md`. A mudança só troca o nome de teste citado (o `test_fixtures` e três testes de `PrepararEstacao` não existem mais) pelo teste que existe. Nenhum mutante apagado, nenhum campo `equivalente` criado ou mexido (o único, no p2, já existia). Sem gatilho de segurança, sem UI, sem contrato de API: acessibilidade e E2E não se aplicam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cada mutante das 3 specs cita teste que existe | script sobre as 3 specs: `def <teste>(` presente no módulo; heredoc-rapido 11/11, p2 6/6 (o equivalente herdado fica de fora), v047-ambiente 11/11 | nome de teste sumido (0 testes onde se exige ao menos 1) | passou |
| O teste citado mata o mutante | job de CI `mutação (specs do diff)` das 3 specs, no head | mutante sobrevivente | passou: os 3 jobs verdes (rc 0 = todos morreram) |
| O mutante de `Path.home()` sem realpath aponta a fatia que o mata | `test_fixtures_fatia_3` + mutação no CI | fixture em fatia diferente da citada | passou |
| Trecho `de` de cada spec do diff está no lugar | `forge-mutante --conferir --base origin/develop` | trecho ambíguo ou ausente | passou: `conferidas: o trecho de cada spec do diff está no lugar` |
| Nenhum mutante apagado ou isentado | diff das specs: só linhas `testes` trocadas, 0 linhas `equivalente`, 0 `id`/`de` removidos | mutante removido para passar | passou |

## Prova de mutação
Rodada no CI do head (`mutação (specs do diff)`, 3 jobs, todos `pass`); não rerrodei a ferramenta no PC, como o brief manda. Pedido sem teste novo de regra: não há vermelho-antes-do-verde a colar; a prova do pedido é a mutação.

## Cenários e resultado real
- Local (afetados): os 2 testes de `PrepararEstacao` e `test_fixtures_as_fatias_cobrem_todas` passam; `test_fixtures_fatia_3` saiu como pulado no PC (não rodou, não vale como aprovado aqui); a prova dele é a mutação do `Path.home()` no CI.
- Controle: a fatia citada existe e a união das fatias cobre o conjunto (`test_fixtures_as_fatias_cobrem_todas`).
- Nota sem achado: `forge-mutante --conferir --todas` na árvore acusa ids repetidos entre specs z075 (fora do diff e do escopo); nenhuma linha cita as 3 specs deste pedido.
- Janela de carga: não é rodada de velocidade nem E2E.
