---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teto-do-registro-unico
commit: 5069d3c287d30dc2611613650fc8aff8bbfd5072
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 E1.3754 (PR 1710, teto de leitura do pedido no forge-check)

- ci: 5069d3c287d30dc2611613650fc8aff8bbfd5072 verde

Diff lido inteiro contra a base `01d6f5b935f3`: 10 arquivos, dos quais 3 de código (`bin/forge-check`, `bin/forge_erros.py`, `bin/forge-testes`).

## Achados

- A1 (recomendado) bin/forge-check:10533 · A mensagem mede o teto pelo caminho citado e a leitura, pelo resolvido: um link com nome de pedido para uma fala de 1 MiB mais 1 byte é recusado, mas a mensagem diz "mais de 2000000 bytes". O mesmo em 10555. A recusa está certa; só o número engana.

## Parecer
**Aprovado.** O número e a data ficam numa função só (`teto_do_pedido`), o `forge-check` a usa apenas para arquivo de pedido, e o resto segue em 1 MiB.

**afrouxamento real: sim.**

- Afrouxa: até 10/01/2027, inclusive, em UTC, os leitores `ler_registro` e `linhas_da_fonte` aceitam pedido de 1.048.577 a 2.000.000 bytes, que antes recusavam. Aplica a DECISÃO DO DONO de 21/12 08:36 (pedido release-0.50.4); o rótulo é do dono.
- Volta sozinho: em 11/01/2027 os dois leitores voltam a 1.048.576 bytes, sem commit nem configuração.
- Não volta sozinho, e não precisa: a função única, a linha do mapa e o caminho resolvido na classificação. Nenhum deles aceita mais do que antes depois do prazo.

### Decisão de escopo: `bin/forge-testes`
**A mudança é necessária e pertence à entrega; fica.** O arquivo faltou no declarado do brief do autor; o defeito é da declaração, não do código. São duas inclusões do mesmo teste:

- Na lista `FORGE_CHECK`: exigida por teste. O `MapaDoForgeCheck` (`tests/test_testes_tocados.py:1366`) reprova todo módulo que usa o `bin/forge-check` e não está na lista. Calculado com as funções do próprio teste: com a linha, nada falta; sem ela, falta `test_teto_do_registro`.
- Na regra de `bin/forge_erros.py`: nenhum teste conhecido a exige, mas é coerente com a mudança. O número e a data moram nesse arquivo, e sem a inclusão quem o alterasse não rodaria, na seleção local, o teste que guarda o prazo. Conferido com `bin/forge-testes --listar bin/forge_erros.py`, que agora traz o teste.

Nenhuma das duas muda o que a ferramenta aceita ou recusa. Resta declarar o arquivo no escopo (E1.3764), sem mudar código.

### Perguntas do brief
- **Só a leitura de pedido subiu?** Sim. Executado com o dia fixado em 24/12/2026 e 10/01/2027: 2.000.000 para `docs/pedidos/<x>.md` e `docs/pedidos/arquivo/<x>.md`; 1.048.576 para desenho, fala, modelo com `_` e caminho fora da raiz.
- **Algo adia o prazo?** Não encontrei. Com o dia em 11/01/2027 e em 01/01/2028, todos dão 1.048.576. A data é literal, o relógio é UTC, e o teste em subprocesso cobre fuso e variável de ambiente. O limite conhecido é o relógio do próprio sistema, já aceito na decisão.
- **Sem o `forge_erros.py` ao lado, sair 2 serve?** Sim. É o contrato que `modulo_do_bin` já tem para os outros módulos: recusa com o nome do arquivo que falta, em vez de escolher um teto por conta própria. O plugin leva os dois arquivos; só cópia parcial cai nisso, e os dois testes que montam uma foram ajustados sem mudar asserção.
- **Uma retomada em `docs/pedidos/` pode contar como pedido quando citada?** Sim, é aceitável. Executado com 1 MiB mais 1 byte: lida como registro e como fonte de citação, recusada em `--retomada`, e recusada como fonte quando está em `docs/kanban/`. A pasta é o critério que o `forge_erros` já usa; distinguir pelo conteúdo criaria uma segunda definição de pedido. O efeito é só de tamanho, acaba no prazo, e o PR o declara.

### Demais itens do checklist
- Testes: `test_teto_do_registro`, `test_conferente_estavel` e `test_brief_forma_aceita` passam aqui (33 testes). As bordas estão cobertas: último dia, dia seguinte, limite exato e mais 1 byte. A troca de tamanho em `tests/test_forge.py` mantém a recusa provada em qualquer data.
- Mutantes: a spec nova e a `par-p2-criterio-forma-4.json` estão verdes nos jobs de mutação do CI deste sha. Não as repeti: a ferramenta recusou rodar por carga na máquina.
- Tamanho: um comportamento, bem abaixo de 150 linhas de código. Fragmento em `changelog.d/` presente; versão e `CHANGELOG.md` intocados.
- CI: lido no sha revisado antes de outro parecer entrar na branch. Fora os verdes, só a `catraca`, que espera o rótulo. Uma primeira rodada de `catraca (conferência)` saiu vermelha por haver outra mais nova no mesmo sha ("esta não decide"); a mais nova passou.
