---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-ja-criada
commit: 80fb549287c952b77987224298b4dbc7acdca2cf
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (BRIEF-COPIA-JA-CRIADA, PR 1272, E1.673)

- ci: 80fb549287c952b77987224298b4dbc7acdca2cf verde (run 47594085221 do CI: suíte 10/10, bateria passos, pareceres, verificações longas e python 3.14, instalação, teto de pulados, todos `success`; a catraca fica de fora pela G3)
- testes afetados, rodados à mão: `python3 -m unittest tests.test_forge_copia.BriefCitaACopiaJaCriada tests.test_forge_copia.BriefSugereACopia`: 32 testes, OK
- mutantes: `bin/forge-mutante tests/mutantes/v049-brief-copia-ja-criada.json`: M1 a M8 morreram; `v0478-clone-nome-unico.json`: M1 a M8 morreram (M4 e M7 por erro do teste declarado, não por asserção, como já era antes do PR); `v0481-docs-ok.json`: M1 a M5 morreram
- tamanho (H1): cerca de 37 linhas de código em `bin/forge-check`, um comportamento só; dentro do teto

## Achados
- A1 (bloqueante) bin/forge-check:11183 · Link no nome do papel passa como cópia já criada: o `realpath` dos dois lados segue o link, e o brief manda trabalhar na cópia apontada (de outro agente ou de fora da pasta). Desfaz a regra do `ocupado` do forge-copia (link nunca livre). É o A1 da segurança; S1 confirma.
- A2 (recomendado) tests/test_forge_copia.py:1057 · `BriefCitaACopiaJaCriada` herda de `BriefSugereACopia` e roda de novo os testes da mãe com o setUp extra (repositório e worktrees). Sugestão: herdar só a base dos auxiliares (`gerar`, `tmp`, `home`), sem os `test_*`.

## Sondas
- S1 · worktree limpa em melhoria/x fora de wt, `ln -s` dela para wt/x-dev-exemplo; `forge-check brief gerar` de código para dev-exemplo · espera: `(novo)` com wt/x-dev-exemplo-2 (link nunca é a cópia do papel) · obtido: `cópia só sua (já criada)` com wt/x-dev-exemplo, o link

## Desenho
- `copia_ja_criada(caminho, branch)`: as três guardas (topo próprio, branch atual, `status --porcelain` vazio) são as certas para "cópia deste papel, pronta". Falta recusar o link antes do `rev-parse` (A1): `os.path.islink(caminho)` devolve `False`, e o topo se compara com `os.path.abspath(caminho)`. O A2 da segurança (origin diferente do repositório do pedido) é dela e já está no parecer de segurança; a correção vale nas mesmas linhas.
- `copia_sugerida(..., reusar)`: a sequência dos candidatos sai do próprio `nome_unico` (o primeiro nome num diretório vazio, depois `-2`, `-3`), então não duplica a fórmula do nome, e o laço para na livre, que o `nome_unico` garante existir; termina sempre. O revisor não reusa (`reusar = etapa not in ETAPAS_DE_PARECER`, COPIA-REVISAO), coberto pelo M8.
- `montar_brief`: a nova linha "(já criada)" vem antes do ramo de parecer; no parecer a `copia` é a livre, que não é cópia git, e o ramo de revisão segue igual.

## Cobertura dos mutantes
Um mutante por guarda mudada, cada um com teste de comportamento do ramo de falha: M1 topo (pasta comum dentro de repositório), M2 branch (outra branch), M3 limpeza (arquivo novo), M4 `reusar` (já criada sai), M5 o laço (a de sufixo -2), M6 a guarda no laço (outra branch antes), M7 a linha do brief, M8 o parecer não reusa. Nenhum teste lê a fonte. Com a correção do A1, a guarda do link pede o M9 e o teste com o link.

## Specs antigas alinhadas
Só o texto do `de` e do `para` mudou, sem trocar o teste nem o alvo da guarda:
- `v0478-clone-nome-unico.json` M7: `copia_sugerida(raiz, branch, papel_destino) if branch else None` passou a `copia_sugerida(raiz, branch, papel_destino, reusar) if branch else None` (e o `para` com `if True`).
- `v0481-docs-ok.json` M3 e M5: `if copia and valor_de_shell_seguro("raiz", copia) and etapa in ETAPAS_DE_PARECER:` passou a `elif ...` (o `para` de M3 com `and False`, o de M5 sem o `valor_de_shell_seguro`).
As guardas continuam com o mesmo sentido, e os mutantes morrem no head.

## Práticas e commits
Três commits na ordem certa (ataque vermelho na develop, correção, alinhamento das specs), Conventional Commits em português e fragmento em `changelog.d/`. Docstrings citam o cartão. Nada de regra afrouxada.

## Parecer
Reprovado pelo A1: defeito provado (S1) que desfaz uma guarda já revisada do CLONE-NOME-UNICO. Correção pequena em `copia_ja_criada` (recusar link e comparar sem seguir link), com teste do link e mutante declarado; o A2 da segurança entra na mesma volta. O A2 deste parecer é recomendado e vira cartão depois do merge.
