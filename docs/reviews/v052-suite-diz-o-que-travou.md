---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-suite-diz-o-que-travou
commit: 04c7de42fc4922d8f75915a313741676e7c9b227
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: parte da suíte que passa do prazo diz quem travou (PR 1763, E900.187)

## Achados
- A1 (bloqueante) scripts/suite-partes.py:504 · o prazo de 720 s vale também no `diario.yml` (`--parte K/5`, job de 20 min), onde partes sãs passaram dele com sucesso em 4 das 6 últimas rodadas (733 a 911 s no passo da suíte): com o PR, sairiam `FAILED (prazo)`
- A2 (recomendado) tests/test_suite_partes.py:524 · o teste do prazo lê só o `ci.yml`; leia todo fluxo que chama `suite-partes.py --parte`, para o próximo consumidor não ficar de fora
- A3 (recomendado) scripts/suite-partes.py:63 · o comentário e o corpo do PR dão 6 min 54 s como a maior parte medida no CI; no `diario.yml` a maior foi 911 s. Corrija os dois junto com A1
- A4 (recomendado) scripts/suite-partes.py:117 · sem o `killpg`, os 3 testes de `PrazoDaParte` seguem verdes: a varredura de descendentes já alcança todos. Tire a parte redundante ou diga no comentário o que só ela cobre

## Parecer
Reprovado por A1. O mecanismo está correto e bem testado; o valor do prazo é que não serve a todos os fluxos que usam o script.

**A1, a prova.** `por_parte` liga o prazo por `GITHUB_ACTIONS`, sem olhar o fluxo nem o N. Chamado com `--parte 1/5` e `2/5` e o `rodar` trocado por um registro, passou 720 s. O que corre antes de o prazo começar (o discover) levou de 3 a 10 s aqui, com a máquina carregada. Duração do passo `Testes do Forge (parte)` nas partes do `diario.yml` que terminaram com sucesso acima de 730 s:

| Rodada | Partes com sucesso acima de 730 s |
|---|---|
| 51782915583 (25/12) | 2/5: 771 s; 5/5: 733 s |
| 51584412828 (24/12) | 1/5: 911 s |
| 51329933122 (23/12) | 2/5: 752 s |
| 51059730777 (22/12) | 2/5: 768 s |
| 50805416403 (21/12) e 50615290024 (20/12) | nenhuma |

Efeito: vermelho falso no Diário, que abre ou comenta issue, e perda do resultado da parte. É o próprio critério de reversão do PR. Saída sugerida: o prazo acompanhar o job que chama (por exemplo, o fluxo informar o dele, com folga sobre os 911 s e abaixo dos 20 min), ou o Diário dividir em mais partes. A escolha é do autor.

**As perguntas do brief**
1. **Prazo e job:** no `ci.yml`, cabe. O preparo leva uns 20 s e o encerramento espera até uns 10 s; sobram mais de 2 min no push (15 min) e mais de 7 no PR (20 min). A maior parte neste head levou 377 s no passo, e 419 s no head anterior. No `diario.yml`, não cabe (A1).
2. **Parte normal:** sai como antes, com veredito, tempos e pulados; a diferença é uma linha ao vivo no stderr por unidade concluída, que os passos que leem o `suite.log` ignoram.
3. **Mutantes:** as 15 trocas das duas specs foram conferidas contra o diff e aplicadas numa cópia de rascunho: cada uma ocorre uma vez, muda o comportamento e morre no teste declarado. Toda condição nova (`if`, `while`, ternário, `or`) tem a sua; nenhuma isenção. Os dois jobs de mutação do CI estão verdes.
4. **Asserção do caso sem unidade em curso:** não afrouxa. Ela foi acrescentada, nenhuma saiu, e a troca do texto `nenhuma unidade` morre nela. Nenhum teste da develop foi mudado.
5. **Código a mais:** só o `killpg` (A4). São 102 linhas (98 e 4), dentro do teto da H1.
6. **Corpo e changelog:** batem com o diff no `ci.yml` e trazem os limites conhecidos, mas omitem o `diario.yml` (A3).

Afrouxamento real: não. Comparado com a develop, nenhuma regra, teste ou invariante saiu; o prazo só acrescenta um caminho vermelho.

Verificado aqui: `PrazoDaParte` (3 testes, OK), as 15 trocas e a sonda do prazo. A suíte inteira ficou com o CI. O estouro num job real do Actions não foi exercitado.

- ci: 04c7de42fc4922d8f75915a313741676e7c9b227 verde
