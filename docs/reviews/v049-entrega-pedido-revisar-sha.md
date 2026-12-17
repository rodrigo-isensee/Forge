---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-pedido-revisar-sha
commit: 895f0bc6e5ea9e2bab43668ad662e9093f387b78
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049 (E1.2630, PR 1568)

Escopo revisado: `0984fc3e..895f0bc6`, dois commits do E1.2612 (bin/forge-check, changelog.d, tests/test_forge.py e duas specs em tests/mutantes/).

## Achados
- A1 (recomendado) tests/test_forge.py:8662 · a classe nova herda de `Conferencia` de tests/test_selo_e_entrega.py pelo import do módulo de teste no meio do arquivo (E402 silenciado); morar no próprio test_selo_e_entrega.py tira o acoplamento entre módulos de teste

## Sondas

## Parecer
Aprovado. O conserto faz o que a etapa E1.2612 pede, nem mais nem menos: sem conferida na branch (`valido is None`), o registro de bug do QA em `docs/qa/bugs/` sai do escopo só pela regra por commit. Cada commit de `Base-sha..head` que o muda (com `--full-history`) só muda `docs/qa/` e traz, na raiz da pasta, o parecer de QA desta branch e pedido com `commit:` igual a um Revisar-sha de brief selado de QA, fora da base e ancestral do commit; o merge vale só sem resolução à mão (`commit_so_de_parecer`). O Revisar-sha não vira o Desde: o teste do caso do PR 1566 confere os 6 commits a partir do Base-sha.

Leitura (`docs/engineering/praticas.md`, regras de leitura):
- nomes e tamanho: duas funções pequenas, cada uma com um propósito; reaproveitam `commit_so_de_parecer`, `revisados_selados`, `ja_na_base`, `frontmatter_do_parecer` e `e_ancestral`, sem duplicar mecanismo. Cerca de 40 linhas de código, dentro do teto H1.
- regras com ID e ADRs: a barreira do E50.6 (autor qa-engineer, ou nenhum autor lido, só com o parecer trazido) segue a de `bug_do_qa_na_volta`. Ajuda (`:127`), docstring e changelog dizem a mesma coisa. A falha do git fecha em todos os ramos (`ls-tree` vazio, `rev-list` vazio, `diff-tree` sem nome).
- segurança: fica com o parecer do `security-engineer` (`R-SEGURANCA`), que revisa o mesmo head em paralelo. O limite conhecido (o frontmatter do parecer é texto de quem commita; a barreira é o hook de escrita em `docs/qa/`) é o mesmo da regra E62.1 e está escrito no docstring.

Guardas e mutantes: as guardas mudadas têm um mutante cada nas duas specs de tests/mutantes/ (a segunda passou de 8). Cada um tem teste do ramo de falha num repositório sintético real, sem ler o texto da fonte. A isenção de `valido is None` como equivalente confere: com a conferida, a regra E62.1 da linha de cima cobre o intervalo menor com a mesma barreira, e a regra por commit é mais estrita. Rodei aqui só a classe nova, `python3 -m unittest tests.test_forge.BugDoQaSemConferida`: 21 testes OK. A mutação das duas specs passou no CI do PR.

- ci: 895f0bc6e5ea9e2bab43668ad662e9093f387b78 verde
o run 50043966058 está verde em todos os jobs, e2e e mutação das duas specs inclusos, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo
