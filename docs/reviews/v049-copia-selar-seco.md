---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-seco
commit: e9326ba0bd0e32afaef3ae08438b03391b6eb5e7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049, E1.3306 (PR 1653, P2b da cópia leve: `forge-copia deps --selar --seco`), revalidação após a volta 1

Segunda rodada, no head e9326ba0bd0e32afaef3ae08438b03391b6eb5e7. O parecer anterior (2c0320b2c, head 19b456e) foi reprovado pelo A1.

## Achados
- A2 (recomendado) bin/forge-copia:724 · O `subconjunto-json` aceita o `.package-lock.json` com `packages` vazio (risco registrado pelo autor). Leve ao desenho do P2c a conferência nos dois sentidos antes de a promoção reusar esta função. Segue da 1.ª rodada, sem mudança.

## Parecer
Aprovado. O A1 está fechado, e o A2 continua recomendado.

- **Delta lido** (`forge-check parecer delta`, 19b456e..e9326ba): `bin/forge-copia`, `tests/test_forge_copia_deps.py` e as specs `tests/mutantes/v049-copia-selar-seco{,-3,-6,-8,-9}.json`. Nada fora desse domínio foi relido.
- **A1 fechado.** O `fora_da_copia` (bin/forge-copia:680-699) agora resolve o alvo componente a componente. Quando o caminho cai num link da própria espera, ele troca o nome pelo alvo do link, recusa link absoluto no meio do caminho e corta em 40 saltos, como o kernel, o que também recusa laço. A sonda S1 da 1.ª rodada (`sonda_link.py`, `dm/s -> ..` e `dm/l -> s/../fora`) rodou de novo contra o head e deu `recusaria …: link absoluto ou para fora da cópia ('l')`, com rc 0. Os casos positivos (`s -> .` com `ok -> s/s/propria`) seguem promovendo. As chaves de `links` vêm da listagem do disco (`manifesto(".", fp)`), conferida contra o `manifesto.json`, então a busca por `dentro` não é contornável por uma grafia diferente do caminho. Fora da pasta do modelo, o caminho é só texto, como a docstring declara. Na espera não há link ali, e na cópia do P2c essa conta é do desenho dele.
- **Resto do delta.** O `!r` nos nomes e no erro (A1 da segurança) não muda o formato da linha `promoveria` para o nome válido, e o teste de ordem foi ajustado para `'lixo'`. Agora `raiz(topo)` e `raiz_do_projeto(topo)` reusam o topo lido com `env -i` e o git blindado, e `livres_no_sandbox(topo, copias)` só usa a `raiz()` quando não recebe a pasta das cópias. O `abrir_sem_link` abre cada nível pelo fd do anterior com `SEM_LINK` e fecha o fd no erro. O mérito desses pontos é da segurança (`R-SEGURANCA`), e aqui eles aparecem só pela forma: funções pequenas, sem duplicação e com nomes claros.
- **Testes e mutantes.** Há 4 testes novos na `Selar`, cada um sobre um ramo de falha por comportamento, sem leitura de fonte. Cada guarda nova tem um mutante: os de `tests/mutantes/v049-copia-selar-seco-8.json` e `-9.json` cobrem as guardas de bin/forge-copia:150, :683-698, :710-714, :758, :777, :794-800 e :1578, e o `isabs(alvo)` e o `pos.pop()` ficam em specs anteriores. À mão, rodei só a classe do diff: `python3 -m unittest tests.test_forge_copia_deps.Selar` deu 24 testes, OK em 10,3 s. Os mutantes ficam para os jobs do CI, citados abaixo.
- **Teto (H1).** `git diff --numstat b673bde..e9326ba` dá 181+23 = 204 linhas em `bin/forge-copia`, mais 1+1 em `stacks/`. O PR declara `teto: excedido, 204 linhas, as correções dos bloqueantes dos três portões sobre o mesmo comando; …`. O motivo se sustenta. O item já entrou no teto, com 150 linhas, e as 54 a mais são só as correções dos bloqueantes de review e segurança (A1 e A3/A4 da segurança), cada uma com o teste que a prova. Se essas correções fossem para outro PR, este seguiria com bloqueantes abertos e não poderia ser mesclado. O PR seguinte teria testes vermelhos sem o comando deste, então nenhuma das partes fica verde e aprovada sozinha. A catraca do CI aceitou a linha (`catraca` e `catraca (conferência)` verdes).
- **Commits.** Um `fix(copia)` com o código e três `test(copia)` com os mutantes e os testes que os matam. As mensagens estão em Conventional Commits, em português.

- ci: e9326ba0bd0e32afaef3ae08438b03391b6eb5e7 verde
O `gh pr checks 1653` no head: tudo verde, inclusive os 12 jobs `mutação (specs do diff)`, `mutação (lista das specs)`, `instalação` e `catraca`. Só `bateria (espera parecer)` está pendente, à espera do parecer.
