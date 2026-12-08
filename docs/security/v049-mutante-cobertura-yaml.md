---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: 07cb3980dc2125c5ee61acb4d41bc30db58c125b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1319, cartão A3, fatia YAML do `--cobertura`)

Gatilhos: controle do Forge (`bin/forge-mutante --cobertura`, analisador de entrada que decide o rc da guarda sem mutante).

Lido: o diff do head `07cb3980` contra a base `74eae991` (`bin/forge-mutante`, `skills/qa-testing/referencia.md`, `tests/test_forge_mutante.py`, `tests/mutantes/v049-mutante-cobertura-yaml.json`) e, do arquivo, `fonte` e o laço do `--cobertura` que decide o rc (`bin/forge-mutante:1054-1071`). CI do head: todos os checks verdes, salvo o `bateria (espera parecer)`, que aguarda este parecer. Os 4 testes novos da classe `Cobertura`, rodados um por vez: OK.

## O que se confirma
- **O rc só endurece.** O caminho do Python não muda. No YAML, a linha `texto sem mutante`, que fica fora do rc, vira `sem mutante`, que entra no rc 1, ou some quando o arquivo inteiro vira `não coberto`, que também fica fora do rc (`:1071`). Nenhuma saída que hoje dá rc 1 passa a dar rc 0.
- **Comentário, `name:` e `with:` não contam.** Isso vale tanto nos testes novos quanto na sonda: `- name: zz` sai `texto`, rc 0, e `# if: x` não sai.
- **YAML estranho não quebra a rodada.** Testei CRLF, uma linha de cerca de 400 KB com `- ` repetido (0,15 s, sem retrocesso explosivo no `CHAVE_DE_GUARDA`) e o YAML inválido do teste. Em todos os casos o rc foi 0 ou 1, nunca 2, e não houve exceção.
- **Âncora e alias não escapam.** `if: *cond` sai `sem mutante`, rc 1. A continuação de `if:` em várias linhas e o corpo de `run: |` entram no bloco.

## Achados
- A1 (bloqueante) bin/forge-mutante:791 · `"if":`, `'if':` e o mapa em fluxo `- {name: b, if: ..., run: ...}` são a chave if/run para o parser de YAML, mas não casam `CHAVE_DE_GUARDA` e saem `texto sem mutante`, rc 0 (S1, S2, S3): a guarda nova escapa por aspas e por fluxo
- A2 (recomendado) bin/forge-mutante:800 · um comentário com tabulação na coluna 0 (`\t# nota`), que a especificação YAML 1.2 aceita (o parser local recusa), deixa o arquivo inteiro `não coberto`, rc 0, junto com o `if:` novo do mesmo diff; o docstring diz "recuo que o YAML recusa"; falhe fechado
- A3 (recomendado) bin/forge-mutante:791 · a chave complexa (`? if` / `: valor`) e a chave com tag (`!!str if: x`) são a chave if para o parser e saem `texto sem mutante`, rc 0; formas raras, cobertas pela mesma correção da A1

## Sondas
- S1 · `.github/workflows/x.yml` com a linha nova `        "if": github.ref == 'x'` antes de `run:` · espera: `sem mutante · .github/workflows/x.yml:7`, rc 1 · obtido: `texto sem mutante · .github/workflows/x.yml:7 · "if": github.ref == 'x'`, rc 0
- S2 · a mesma linha com aspas simples, `        'if': github.ref == 'x'` · espera: `sem mutante · .github/workflows/x.yml:7`, rc 1 · obtido: `texto sem mutante · .github/workflows/x.yml:7 · 'if': github.ref == 'x'`, rc 0
- S3 · linha nova `      - {name: b, if: github.ref == 'x', run: echo b}` no fim dos steps · espera: `sem mutante · .github/workflows/x.yml:8`, rc 1 · obtido: `texto sem mutante · .github/workflows/x.yml:8 · - {name: b, if: ...`, rc 0

## Detalhe dos achados
**A1.** Evidência: o regex em `bin/forge-mutante:791` só aceita `if` ou `run` sem aspas, no começo da linha, depois de espaços e de `- `. O parser de YAML da stack lê `"if": x` e `{if: x, run: y}` como a mesma chave `if`. Caminho de ataque: o autor do PR, por descuido ou para fugir do mutante, escreve a condição nova do workflow com a chave entre aspas ou num step em fluxo. O `--cobertura` então sai rc 0, e a condição de CI entra sem mutante, que é o que o cartão A3 fecha. Severidade baixa: é preciso escrever o PR, e o efeito é a guarda de processo, não acesso. Mesmo assim, é defeito provado no controle do delta, e o brief pede esse caso explicitamente. Correção mínima: no `CHAVE_DE_GUARDA`, aceitar a chave entre `"` ou `'`. Na linha que contém `{`, buscar `(?:^|[{,\s])["']?(?:if|run)["']?\s*:` em qualquer posição e tratar a linha como guarda. Contar a mais só endurece. Somar sondas S1 a S3 como teste e um mutante para cada ramo novo. Esforço P. Dono: o autor do PR 1319.

**A2.** Evidência: `bin/forge-mutante:800` devolve None na primeira linha com tabulação na coluna 0 que não está em branco, e o arquivo cai em `não coberto`, fora do rc (`:1056`, `:1071`). Caminho: uma linha `\t# nota` acrescentada ao mesmo workflow esconde o `if:` novo inteiro. Se o executor do CI aceita essa linha, não verifiquei: o parser local a recusa, e por isso o achado é recomendado e não bloqueante. Correção mínima, falhando fechado: tratar a tabulação na coluna 0 como `sem mutante` com rc 1, ou ignorar a linha cujo resto, depois da tabulação, é comentário ou vazio. Em qualquer dos dois, acertar o docstring. Esforço P. Dono: o autor.

**A3.** Evidência: `:791`. Caminho: o mesmo da A1, com formas que quase ninguém usa num workflow. Correção: a mesma busca da A1, que pode incluir a linha `? if` e a linha com tag. Esforço P. Dono: o autor.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Análise estática e sondas locais na cópia própria, com o próprio harness de `tests/test_forge_mutante.py`. Para a validade do YAML, usei o parser da stack que já estava instalado. O validador de workflows e os varredores de segredo e de SAST não estão no PATH, o que fica como lacuna. Nenhum deles se aplica a este delta, que não toca workflow nem segredo.
