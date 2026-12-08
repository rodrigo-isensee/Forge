---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-promover-dryrun
commit: 12071320efb9f348992b3119168d981f9f996d03
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049, fechar-promover-dryrun (E1.911, PR 1309)

Escopo lido: `git diff ac3cf44d..12071320` (5 arquivos; código: +12 linhas no bloco do `--promover --dry-run` de `bin/forge-fechar`, mais 1 linha de comentário; dentro do H1).

- ci: 12071320efb9f348992b3119168d981f9f996d03 verde

`gh pr checks` no head: todos `pass` (suíte 1/10 a 10/10, instalação, catraca (conferência), bateria (passos), verificações longas); só `bateria (espera parecer)` pendente, que espera os pareceres.

## Achados
- A1 (recomendado) bin/forge-fechar:2118 · o P2 real busca antes os commits dos pareceres (buscar_pelos_prs, buscar_de) e o --dry-run não; com um deles ausente no clone, o --dry-run recusa onde o real passaria e a dica só fala da homolog. Sugestão: citar também git fetch origin develop na nota.

## Parecer
**Aprovado.** O `--promover <sha> --dry-run` confere o sha com `git cat-file -e` (blob e sha inexistente recusam), exige a `origin/homolog` local com a mensagem do `git fetch` e chama a mesma `conferir_1c` da rodada real, então a recusa sai com rc 1, a saída do `--conferir-ref` e "nada foi aberto nem mesclado". O caminho real (`promover_marca`, linha 1805 em diante) não é tocado pelo diff.

Só leitura: o bloco não faz fetch, push, gh nem escrita; `conferir_1c` roda o `promover-homolog.py --conferir-ref`, que é só leitura e sem fetch por contrato (cabeçalho do script, PH-1). O teste do ataque 7 tira foto de `for-each-ref`, `status` e `ls-remote origin` antes e depois, com o script passando e recusando.

Ataques da seção C1 do lote: 1 a 7 cobertos por teste no módulo novo (o 6 com sha mal formado, sha inexistente e blob). O prazo de 300 s do ataque 4 é o `timeout` de `conferir_1c`, já existente, sem teste novo (aceito no brief).

Guardas do diff: as três linhas de guarda (cat-file com die, rev-parse com die, chamada de `conferir_1c`) têm um mutante cada em `tests/mutantes/v049-fechar-promover-dryrun.json`, e os três morreram nesta rodada (`bin/forge-mutante`, rev 12071320efb9). `bin/forge-mutante --cobertura --base ac3cf44d` imprime "não coberto: bin/forge-fechar" com rc 0: é o limite conhecido da cobertura que só lê Python (cartão MUTANTE-COBERTURA-SO-LE-PYTHON), não falta de mutante.

Rodado à mão: `python3 -m unittest tests.test_fechar_promover_dryrun` (8 testes, OK) e `shellcheck bin/forge-fechar` (rc 0). Documentação: a frase nova em `docs/fechamento-integrador.md` e o fragmento em `changelog.d/` batem com o comportamento. Commits: 2, Conventional Commits em português, com a etapa.
