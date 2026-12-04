---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-historico-brief-removido
commit: a0806ed24ff531f970c15dcb3ca328bc75a3da5a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (PR 1171, I-213, etapa E1.130)

Review de código da entrega E1.113 no head `a0806ed2`, base `55810d1c`, por instância diferente do autor, na cópia `~/.forge-contrib/wt/v049-historico-brief-removido-tech-lead-2`.

- ci: a0806ed24ff531f970c15dcb3ca328bc75a3da5a verde

## Achados
- A1 (recomendado) tests/test_historico_sem_remover_selo.py:140 · as três formas são absolutas; falta um `file_path` relativo (`docs/pedidos/../pedidos/p1.md` com o `cwd` do hook na raiz): o mutante que tira o `os.path.join(str(pasta), ...)` sobrevive. Cartão depois do merge.

## O que foi conferido
- **Escopo (item 1 do checklist):** o diff faz o que a E1.113 pede no recorte que sobrou na base. As sondas S3 e S5 na forma literal já recusavam desde o #1128; o furo era o `file_path` não normalizado chegar cru ao regex `docs/pedidos/[^/]+\.md$` do `texto_do_pedido`. Nada a mais: 5 linhas de código no hook, dentro do teto H1.
- **Normalização em `remove_linha_protegida`** (`hooks/conformidade.py:1748-1753`): `os.path.normpath(os.path.join(str(pasta), os.path.expanduser(caminho)))`, idêntica à do `acrescenta_linha_de_portao` (`hooks/conformidade.py:1699`). As duas guardas do mesmo `arquivo()` passam a ler o mesmo caminho; `pasta` é o `self.h.cwd()` (`hooks/_comum.py:2640`, o `cwd` da entrada do hook ou o do processo), o mesmo argumento já passado ao `checar_escrita` e ao `acrescenta_linha_de_portao`. Relativo resolvido contra a pasta do hook, como na guarda irmã: coerente. Sem `realpath`, por decisão de custo do corpus já registrada no #1128; o link de outro nome segue fora, listado nos riscos do PR.
- **Teste dos três caminhos** (`tests/test_historico_sem_remover_selo.py:136-155`): S3, S5 e o Write pelas formas barra dupla, `./` e `../`, mais a contraprova do acréscimo pelas três formas; afirma o mínimo de 12 casos (item 11), o rc 2 com a mensagem da trava nas recusas e o rc 0 nas contraprovas. Teste de comportamento pelo hook real, não leitura da fonte.
- **Vermelho antes:** com o `hooks/conformidade.py` da base `55810d1c` no lugar, o teste novo dá `FAILED (failures=9)`, exatamente as nove recusas (S3, S5 e write × três formas); as três contraprovas passam. Árvore restaurada depois.
- **Guardas do diff:** linha de guarda mudada é a chamada `if remove_linha_protegida(caminho, entrada, self.h.cwd()):` (HN-M2) e a leitura normalizada (HN-M1); um mutante por linha em `tests/mutantes/v049-historico-brief-removido.json`. O `de` do HS-M10 (`tests/mutantes/v048-historico-sem-remover-selo-2.json`) segue a linha mudada; é o mesmo texto e a mesma troca do HN-M2, que morreu, então o `de` casa.
- **Commits:** um só, Conventional Commits em português, com o fragmento `changelog.d/v049-historico-brief-removido.md` e sem tocar `CHANGELOG.md` nem a versão.
- **Segurança e QA:** pareceres próprios em paralelo; não refeitos aqui.

## Provas rodadas
- `python3 -m unittest tests.test_historico_sem_remover_selo` no head: `Ran 4 tests` · `OK`.
- O teste novo com o hook da base: `FAILED (failures=9)`.
- `bin/forge-mutante --processos 1 tests/mutantes/v049-historico-brief-removido.json`: `HN-M1 · morreu · hooks/conformidade.py:1753`, `HN-M2 · morreu · hooks/conformidade.py:2524`, rc=0 (carga abaixo de 8 antes de cada execução).
- `gh pr checks 1171`: run 47269748169, `headSha` a0806ed2, conclusão `success`; todos os checks verdes, pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

## Sondas

## Parecer
Aprovado. A correção fecha o furo do caminho não normalizado no Write e no Edit pela mesma normalização que a guarda irmã já usava, com teste que falha na base e mutantes declarados que morrem. O A1 é recomendado: vira cartão nas ideias depois do merge.
