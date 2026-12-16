---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 9d2ebc6869433eb084cf27820873c60fa16f1be6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-selar-repositorio (PR 1558, E1.2492)

Code review do PR 1558 (issue 1524, E1.2479): o `brief selar` calcula Base-sha e Revisar-sha no repositório declarado na linha `Repositório:` do cabeçalho do brief, que o `brief gerar --codigo-em` passa a gravar. Instância distinta do autor; base `3274417` (merge-base com a `develop`), 3 commits.

## Achados
- A1 (recomendado) bin/forge-check:12282 · o head e o --desde das linhas `forge-check entrega` no repositório do código ficam sem teste: trocar `repo` por `raiz` nas linhas 12282 e 12283 deixa os 17 casos de tests/test_selo_repositorio.py verdes; um caso com `## Histórico` de base no pedido os cobre.
- A2 (recomendado) bin/forge-check:12269 · a saída cedo com `Repositório:` inválido pula também o hash das decisões, e o `brief_vencido` (12238) só lê as correções: brief selado cuja pasta de código sumiu deixa de avisar no hook `agentes`; devolver o motivo ali o mostra.

## Sondas

## Parecer
Aprovado. Faz o que o E1.2479 pede, sem mais: sem a linha `Repositório:`, `repositorio_do_brief` devolve a raiz e `refs/remotes/origin/`, e todos os cálculos seguem como antes (o caso `SemALinha` prova os dois lados); com ela, a validação é a mesma do `--codigo-em` (`repositorio_do_codigo`: absoluto, forma de shell, topo git, fora do `.git` comum do controle) e a falha é fechada (nada se corrige, reprova `base:`). A branch e a base vão por `refs/heads/` no repositório do código, coerente com o E1.2342 (o teste da tag homônima cobre as duas).

Mudança em `aviso_de_base_sha` (pedida no brief): sem a linha, o comportamento e a mensagem são idênticos (`origin/<base>`); com ela, lê branch e base no repositório do código e a mensagem cita `refs/heads/<base>`; linha inválida reprova também na checagem do `forge-check brief`, e a duplicação com a reprova do selo some pelo `dict.fromkeys` do `cmd_brief_selar` (ordem preservada; só tira linha idêntica), coberto pelo caso `test_caminho_invalido_reprova_uma_vez`. Ela continua só de leitura e offline.

Arquivos fora da lista do brief do autor, todos justificados:
- `tests/test_aq5_parecer_novo.py`: só as 2 chamadas a `corrigir_revisar_sha` com o parâmetro `ref` novo, com o mesmo valor da branch, sem mudar o que o teste afirma.
- `bin/forge-testes`: o teste novo carrega o `forge-check`, e o mapa `FORGE_CHECK` o liga a ele (mesmo padrão das entradas vizinhas).
- `skills/checagem-do-brief/por-tema.md`: a documentação afetada, na mesma entrega; o texto bate com o código (linha gravada pelo `gerar --codigo-em`, cálculo por `refs/heads/`, caminho fora do topo git de outro repositório reprova).
- `tests/mutantes/v049-selar-repositorio-2.json`: a segunda spec, por passar de 8 mutantes (as guardas de ancestralidade da checagem, da volta e o Revisar-sha pela ref); cita os casos certos, e os dois arquivos mataram tudo no CI (`mutação (specs do diff)` verde nas duas).

Rodado aqui: `python3 -m unittest tests.test_selo_repositorio tests.test_aq5_parecer_novo tests.test_repo_codigo_brief`, 33 casos, OK; a sonda do A1 (troca nas linhas 12282 e 12283, o arquivo restaurado depois), 17 casos OK com a troca. Tamanho dentro do teto H1 (cerca de 50 linhas de código em `bin/forge-check`), um comportamento só. Commits em Conventional Commits, coerentes (fix, test, refactor). Segurança fica com o parecer próprio (`R-SEGURANCA`): o caminho lido do brief só roda git de leitura, após a mesma validação do `--codigo-em`.

- ci: 9d2ebc6869433eb084cf27820873c60fa16f1be6 verde
Run `CI` 49734753570 no head: success (suíte 10/10, mutação das specs, instalação, verificações longas). O `catraca (conferência)` vermelho do run 49734753451 é do texto antigo do PR (faltavam "Projeto de origem" e "Como medir"); o run 49735198599 da Catraca no mesmo sha, depois da edição do texto, deu `conferência verde, falta rótulo`. Nenhum run do head foi cancelado por envio de parecer.
