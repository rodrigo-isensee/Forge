---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-afetados-varreduras
commit: d65fbc2e708da68419a7123c6cb7bbb22853866a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1460, as classes de varredura no plano do forge-testes, E1.2019)

- ci: d65fbc2e708da68419a7123c6cb7bbb22853866a verde

## Gatilhos
Gatilhos: controle do Forge (bin/forge-testes, que o .githooks/pre-push chama no modo `FORGE_PREPUSH_SUITE=afetados`).

## Escopo lido
1.ª rodada, diff inteiro `a516d1ea..d65fbc2e`: `bin/forge-testes` (`varreduras`, `TOCA_AS_VARREDURAS`, o uso em `planejar`, `planejar_afetados` e `corte_local`, `contar_testes` por classe, `comando_dirigido` e os dois comandos de `main`), `tests/test_testes_tocados.py` (`VarredurasNoPlano`, `VarredurasNaExecucao`), as specs `tests/mutantes/v049-afetados-varreduras.json` e `-2.json`, o realinhamento de `tests/mutantes/v048-afetados-catraca-custo-3.json` e o fragmento do changelog. Relidos também o que as 4 classes varrem (tests/test_ambiente_git.py:229, tests/test_reval_delta.py:190-207, tests/test_forge_mutante.py:2911 e o caso de `ConferirTodas` que roda na raiz) e os leitores do `--listar` (`modulos_listados` e `limitar` em bin/forge-mutante, `ponta_dirigida` em scripts/conferir-reversao.py). O head remoto 1491a50d só soma os pareceres de review e QA.

## Conclusão
O código de saída não se perde: os dois comandos rodam sempre (bin/forge-testes:1689) e vale o primeiro diferente de zero, sinal incluso (bin/forge-testes:1690); com a catraca, `desfecho` recebe esse código e devolve 1. Sonda local num repositório temporário (módulo do diff vermelho, `test_reval_delta.Guarda` verde): plano `dirigido (test_reval_delta.Guarda, test_sugerir)` e saída 1. Classe que sumiu do módulo faz o segundo comando falhar (fechado). O `--listar` continua uma linha só e casa o `PLANO_DIRIGIDO` do forge-mutante; nome de classe no plano só restringe `limitar` a menos testes, o que deixa mutante vivo e reprova (fechado). Os 4 testes novos rodados aqui: OK.

Ficam duas recomendações de severidade baixa. O `--afetados` não é portão (o CI do PR roda a suíte inteira e é obrigatório para o merge), então nenhuma das duas deixa passar código para a develop; elas furam o aviso local que este item quer dar.

## Achados
- A1 (recomendado) bin/forge-testes:433 · TOCA_AS_VARREDURAS só casa tests/ no 1.º nível; a Guarda (tests/test_reval_delta.py:190-191) varre tests/ inteiro fora do corpus. Diff de tests/evals/test_placar.py que cita docs/propostas/ deixa a Guarda fora do --listar e do --afetados, e ela reprova no CI.
- A2 (recomendado) bin/forge-testes:1690 · nenhum teste prova o vermelho do 1.º comando com o 2.º verde: trocar a linha por "o código do último comando" passa em test_testes_tocados e test_afetados_catraca_custo (248 testes OK); a perda do vermelho dos módulos ficaria sem guarda.

## Sondas

## Detalhe dos achados
**A1.** Evidência: bin/forge-testes:433 (`tests/([^/]+\.py|mutantes/[^/]+\.json)`) contra tests/test_reval_delta.py:190-191 (`PASTAS` inclui `tests`; `CORPUS` só tira `hooks`, `fixtures`, `transcricoes`, `migracoes` e `mutantes`). Sonda: acrescentei a tests/evals/test_placar.py uma linha de comentário citando `docs/propostas/x.md`; o `--listar -- tests/evals/test_placar.py` não traz `test_reval_delta` (nem a classe nem o módulo), o `planejar_afetados` também não, e a classe `test_reval_delta.Guarda` rodada à mão reprovou (1 falha em 2); arquivo restaurado depois. As subpastas de tests/ fora do corpus hoje: `apoio_pathlib_312`, `bancada`, `comparar`, `comportamento`, `evals`, `hooks_velhas`, `provas`. Caminho: um agente muda teste de subpasta, o envio local fica verde e o vermelho só aparece no CI, o retrabalho que o item quer cortar (PR 1430, 1439, 1445). Severidade: baixa. Correção mínima: casar qualquer arquivo de tests/ fora do corpus da Guarda, por exemplo `tests/(?!(?:hooks|fixtures|transcricoes|migracoes|mutantes)/).+|tests/mutantes/[^/]+\.json`, e um caso em `VarredurasNoPlano` com `tests/evals/test_placar.py`. Esforço: P. Dono: o autor do PR.

**A2.** Evidência: bin/forge-testes:1689-1690; o único teste da execução (tests/test_testes_tocados.py:1015) tem o módulo verde e a classe vermelha, e as specs do item só invertem o filtro do `next`. Sonda: troquei a linha 1690 pelo código do último comando e rodei os módulos tests.test_testes_tocados e tests.test_afetados_catraca_custo: 248 testes OK (arquivo restaurado depois). Caminho: refatoração futura que fique só com o último código perde o vermelho do grupo em paralelo sempre que a classe de varredura passa, e o envio local sai 0 com teste vermelho. Severidade: baixa (hoje correto, sonda com o código real dá 1). Correção mínima: um caso em `VarredurasNaExecucao` com o módulo do diff vermelho e a classe verde, esperando saída 1, e um mutante na spec do item que troque o `next` pelo último código. Esforço: P. Dono: o autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head revisado verde (a suíte nas 10 partes, catraca e instalação; o head remoto só soma pareceres, "árvore já provada" verde). Sem varredura de segredo nem de dependência pertinente: o diff não toca dependência, workflow nem credencial.
