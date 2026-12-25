---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-suite-diz-o-que-travou
commit: e3bd0123b2f99287a8f02c464d595d4417243848
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: parte da suíte que passa do prazo diz quem travou (PR 1763, E900.220)

## Achados
- A5 (recomendado) tests/test_suite_partes.py:540 · renomeado o fluxo no `diario.yml`, o teste segue verde e a parte volta calada aos 720 s: a medida de 911 s é buscada pelo mesmo nome. Afirme que toda chave de `PRAZO_POR_FLUXO` é o `name:` de um fluxo achado, ou prenda a medida ao arquivo
- A6 (recomendado) scripts/suite-partes.py:63 · o comentário diz que a maior parte medida no CI é 6 min 54 s; neste head a parte 10/10 levou 452 s (7 min 32 s) no passo. O mesmo número está no teste (linhas 530 e 540). Atualize os dois
- A7 (recomendado) scripts/suite-partes.py:169 · "Rode esse teste sozinho" sai sempre, também quando a causa é `nenhuma unidade` ou não há último teste iniciado, e aí não há a que "esse" se refira. Ponha a frase só quando houver o nome

## Parecer
Aprovado. Revalidação do parecer sobre 04c7de42f, que reprovou por A1; delta lido: 4e0a93343..e3bd0123b, e o entorno em `rodar`, `por_parte` e no `esperar` do `suite-paralela.py`.

**Achados anteriores**
- A1 (bloqueante): resolvido. O prazo sai de `GITHUB_WORKFLOW` e vale 1020 s no Diário.
- A2: resolvido. O teste lê todo fluxo que chama `suite-partes.py --parte` e exige que sejam `ci.yml`, `diario.yml` e `release.yml`. Resta a renomeação (A5).
- A3: resolvido quanto ao Diário, no código e no corpo do PR. O número do CI envelheceu (A6).
- A4: resolvido pela saída do comentário, que diz o que só o `killpg` cobre.

**As perguntas do brief**
1. **Prazo do Diário:** tem folga e cabe. São 109 s sobre os 911 s, a maior parte sã. O preparo levou de 10 a 33 s nas 20 partes das 4 rodadas relidas; com 33 s de preparo, uns 10 s de descoberta, 1020 s de prazo e até 10 s de encerramento, o job vai a uns 1073 s dos 1200. A folga de 12% sobre a maior medida é a menor dos fluxos; o critério de reversão do PR cobre o caso de se mostrar curta. Troca no corte do job: com 19 min, o teste cai. Troca do nome do fluxo: o teste **não** cai (A5). Não bloqueia: hoje o nome bate e o comportamento está certo.
2. **A2 a A4:** acima.
3. **Comentário da linha 63:** recomendado. É só o texto: os 720 s seguem 268 s acima dos 452 s, e nenhum comportamento depende do número.
4. **`colher_orfaos`:** não toma o código de um filho do `Popen`: a espiada não colhe, e o laço para no primeiro morto que seja filho. Nesse caso a colheita dos órfãos atrás dele só adia: o `esperar` faz `poll` de todos os filhos logo depois, e a volta seguinte (0,2 s) colhe. Provado com dois filhos mortos antes de dois órfãos: na 1.ª volta os órfãos ainda respondiam, na 2.ª não, e os códigos 3 e 4 chegaram ao `Popen`.
5. **Mutantes:** as 8 trocas da terceira spec foram conferidas contra o diff e aplicadas numa cópia de rascunho: cada uma ocorre uma vez e morre no teste declarado. A troca ajustada na primeira spec acompanha a linha que mudou. Fora da lista, a colheita sem `WNOHANG` também morre, em dois testes. A supressão de `AttributeError` não tem mutante: só importa onde falta `os.waitid`, o que o CI não exercita, e tirá-la deixa os testes verdes.

**Tamanho:** 128 linhas de código (124 e 4), dentro do teto da H1.

Afrouxamento real: não. Comparado com a develop, nenhuma regra, teste ou invariante saiu; o prazo maior do Diário afrouxa só um limite que a develop não tem.

Verificado aqui: `PrazoDaParte` inteiro (OK), as 8 trocas, as trocas do nome e do corte no `diario.yml` e a ordem de colheita. A suíte inteira ficou com o CI, cuja rodada neste head terminou verde. O estouro num job real do Actions e o prazo num Diário real não foram exercitados.

- ci: e3bd0123b2f99287a8f02c464d595d4417243848 verde
