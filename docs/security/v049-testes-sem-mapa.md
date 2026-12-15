---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-sem-mapa
commit: 7b498d228af5beed58d5d4fa27f8b38cfa14797b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1496, FORGE-TESTES-SEM-MAPA, revalidação E1.2250)

Gatilhos: arquivo sensível da catraca (bin/forge-testes), controle que decide quais testes rodam (consumido pelo forge-mutante da CI)

## Resumo
Esta é a volta por delta sobre o parecer anterior (commit 4b12c220). A rodada anterior fica no git.

Delta lido (4b12c220..7b498d22, só o domínio): `bin/forge-testes:404` (docstring) e `bin/forge-testes:419-420` (a guarda da pasta). Também li o teste novo em `tests/test_testes_tocados.py` (classes Mapa e Execucao) e a spec `tests/mutantes/v049-testes-sem-mapa-2.json`. O resto do domínio no intervalo (`bin/forge-check`, `bin/forge-copia`, `bin/forge-fechar`, `bin/forge_voltas.py` e as specs) veio da develop pelo merge 7b498d22 e é igual ao da base 8790562b.

Achados anteriores:
- A1 (bloqueante): **fechado** para a pasta existente (`bin/forge-testes:419`). S1 a S3 voltam à suíte completa. Variações conferidas: `./bin` e `bin/..` também vão à completa; um link simbólico na raiz que aponta para `bin` vai à completa (`is_dir` segue o link). Uma pasta que casa com o mapa (`hooks/lib`, `skills/qa-testing`) segue o plano dirigido dela, igual à base. Os dois testes novos passam localmente. As duas specs de mutante do diff estão verdes na CI.
- A2 (recomendado, não explorável): **aberto**, sem mudança (`bin/forge-mutante` está fora do delta). Segue como cartão próprio do tech-lead.

Achado novo, na própria guarda do delta:
- A pasta pedida que não existe mais no disco (pasta apagada no trabalho) ainda sai "nada a rodar" com rc 0 (A3, S4). O módulo de teste apagado dentro dela, pedido sozinho, vai à completa.

CI do head 7b498d22: todos os checks verdes, mutação das duas specs do diff inclusa. Só `bateria (espera parecer)` está pendente.

## Achados
- A2 (recomendado) bin/forge-mutante:1835 · não explorável: aberto, sem mudança; o equivalente e o par sozinho perdem testes no limitar. Cartão próprio do tech-lead
- A3 (bloqueante) bin/forge-testes:419 · a guarda só vê pasta existente: pasta de testes apagada no trabalho (tests/evals removida) pedida sai "nada a rodar" rc 0, e o módulo apagado dentro dela pedido sozinho vai à completa; na base, completa

## Sondas
- S1 · bin/forge-testes --listar -- bin · espera: suíte completa (bin sem mapa) · obtido: "suíte completa (bin sem mapa)", rc 0
- S2 · bin/forge-testes bin (sem --listar) · espera: suíte completa ou rc diferente de 0 · obtido: rc 2, plano completo recusado com a suíte rodando, nenhum "nada a rodar"
- S3 · bin/forge-testes --listar -- . · espera: suíte completa (. sem mapa) · obtido: "suíte completa (. sem mapa)", rc 0
- S4 · com tests/evals removida da árvore: bin/forge-testes --listar -- tests/evals · espera: suíte completa, como tests/evals/test_erros_por_papel.py e como na base 8790562b · obtido: "nada a rodar (nenhum teste para os caminhos pedidos)", rc 0

## Detalhe dos achados
**A3.** Evidência: `bin/forge-testes:419`. A guarda é `(raiz / caminho).is_dir()`, que só vê a pasta que ainda existe no disco. Na S4, a cópia de revisão foi alterada só no disco e restaurada depois: com `tests/evals` removida, o pedido `tests/evals` (ou `tests/evals/`) entra em `sem_mapa` e o plano dá "nada a rodar" com rc 0. Sem `--listar`, o rc também é 0 e nenhum teste roda. O mesmo caminho na base 8790562b dava a suíte completa. Já o módulo `tests/evals/test_erros_por_papel.py`, pedido sozinho, vai à completa pela regra do módulo de teste apagado (`bin/forge-testes:417`). A pasta que o contém escapa dessa regra. O mesmo vale para uma pasta inexistente qualquer (`naoexiste`, `tests/naoexiste`).

Caminho do problema: o autor (agente) apaga um pacote de testes e pede a pasta como prova local. Recebe rc 0 sem nenhum teste rodado, e a decisão dá rc 0 só a quem pede arquivo. É a mesma família do A1, agora na dimensão "pasta apagada". A CI do PR roda a suíte inteira, então o defeito não chega à develop sozinho. Severidade baixa, mas o defeito está provado contra o requisito do cartão (o teste apagado e a pasta seguem na completa, conforme a docstring em `bin/forge-testes:404`).

Correção mínima: na linha 419, trocar `(raiz / caminho).is_dir()` por `not (raiz / caminho).is_file()`. Assim, a pasta, a pasta apagada, o caminho inexistente e o link quebrado vão à completa. Localmente, a completa é recusada com rc 2, que é falha fechada e sem custo. O arquivo existente sem mapa segue a decisão do dono (sem_mapa, aviso e rc 0). Alternativa, se o dono quiser manter o arquivo apagado sem mapa em sem_mapa: mandar à completa também o caminho que é árvore em HEAD ou no ancestral comum (`git cat-file -t <rev>:<caminho>` igual a `tree`). Junto vêm um caso no teste da classe Execucao, com uma pasta de testes criada e removida numa cópia temporária, e o mutante dessa guarda na spec `tests/mutantes/v049-testes-sem-mapa-2.json`. Esforço P. Dono: tech-lead (autor da E1.2229).

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática, com sondas locais de `--listar` e uma execução sem `--listar` no head 7b498d22, no head anterior 4b12c220 e na base 8790562b (o script de cada commit tirado com `git show`, junto do módulo de apoio dele). Também rodei os dois testes novos. Faltam no ambiente: o varredor de segredos, o SAST e os linters de workflow. A lacuna não pesa aqui, porque o delta não toca workflow nem segredo.
