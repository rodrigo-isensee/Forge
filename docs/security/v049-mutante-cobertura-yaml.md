---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: d0759676f1734a5ba440772da45bb4ae9dec4639
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1319, cartão A3), volta 1

Gatilhos: controle do Forge (`bin/forge-mutante --cobertura`, analisador de entrada que decide o rc da guarda sem mutante).

Delta lido (`forge-check parecer delta`, `07cb3980..d0759676`): no domínio, `bin/forge-mutante` (`CHAVE_DE_GUARDA`, `CHAVE_EM_FLUXO`, `guardas_do_yaml`, a `isenta` em `analisar_texto`, a ajuda) e `skills/qa-testing/referencia.md`. A rodada anterior fica no git. CI do head: todos os checks verdes, salvo o `bateria (espera parecer)`. A classe `Cobertura` inteira (68 testes, com os 3 novos) passou na cópia própria, junto com as sondas.

## Estado dos achados anteriores
- A1 (fechado) aspas e fluxo: `"if":`, `'if':` e `- {name: b, if: x, run: y}` saem `sem mutante`, rc 1 (sondas S1 a S3 refeitas no head), com teste em `tests/test_forge_mutante.py:1308`.
- A2 (fechado) `\t# nota` não esconde mais o `if:` novo (`bin/forge-mutante:808`), que sai `sem mutante`, rc 1; teste em `:1325`.
- A3 (fechado) `!!str if:`, `&a if:` e `? if` saem `sem mutante`, rc 1; teste em `:1308`.

## O que se confirma no delta
- **O rc só endurece:** a nova regex aceita tudo o que a antiga aceitava, e a busca em fluxo só soma blocos. O `\t# nota` passou de `não coberto` (rc 0) a lido. A `isenta` do YAML é declarada na spec, com motivo; o trecho tem de ser único no arquivo e ficar dentro das linhas novas do bloco (`cruza`), e a isenta que não cruza sai `isenta velha`, rc 1 (teste em `:1329`). Paridade com a condição Python, sem afrouxar.
- **Sem retrocesso explosivo:** a linha com 60 mil tags `!a` e a de 200 mil `{,` levam 0,17 s cada, rc 0 sem exceção.

## Achados
- A4 (bloqueante) bin/forge-mutante:797 · o fluxo só abre depois de `{` ou `,`: a sequência em fluxo `steps: [run: echo x]` (o parser lê `[{run: echo x}]`) sai `texto sem mutante`, rc 0 (S4). Correção: `[{,\[]` no início do `CHAVE_EM_FLUXO`, com teste e mutante
- A5 (recomendado) bin/forge-mutante:797 · a chave com tag dentro do fluxo (`- {name: b, !!str if: x}`, S5) e a chave entre aspas duplas com escape (`"\x69f": x`, que é `if` para o parser, S6) saem `texto sem mutante`, rc 0. Correção: aceitar `(?:[!&]\S*[ ]+)*` no fluxo e tratar como guarda a chave entre aspas duplas que tem `\`

## Sondas
- S4 · linhas novas `  u:` / `    runs-on: x` / `    steps: [run: echo evil]` no fim do workflow · espera: `sem mutante · .github/workflows/x.yml:10`, rc 1 · obtido: `texto sem mutante · .github/workflows/x.yml:8 · u:`, rc 0
- S5 · linha nova `      - {name: b, !!str if: github.ref == 'x'}` · espera: `sem mutante · .github/workflows/x.yml:8`, rc 1 · obtido: `texto sem mutante · .github/workflows/x.yml:8 · - {name: b, !!str if: ...`, rc 0
- S6 · linha nova `        "\x69f": github.ref == 'x'` antes de `run:` · espera: `sem mutante · .github/workflows/x.yml:7`, rc 1 · obtido: `texto sem mutante · .github/workflows/x.yml:7 · "\x69f": ...`, rc 0

## Detalhe dos achados
**A4.** Caminho de ataque: o mesmo da A1. O autor do PR escreve os steps do job novo como sequência em fluxo, e a condição de CI entra sem mutante, com rc 0. A correção da A1 cobriu o mapa em fluxo (`{`), mas não o par implícito na sequência em fluxo (`[`), que é a mesma família. Severidade baixa (mesma razão da A1), mas é um defeito provado no código novo do delta. Esforço P. Dono: o autor do PR 1319.

**A5.** Caminho: o mesmo, mas com formas deliberadas, que ninguém escreve por descuido. A S5 combina duas formas já aceitas uma a uma (tag e fluxo). A S6 é escape de aspas duplas. Pela regra de proporcionalidade, fica como recomendado. Volta antes do merge. Esforço P. Dono: o autor.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Fiz análise estática e sondas locais na cópia própria, com o harness da classe `Cobertura`. Para conferir como o YAML é lido, usei o parser da stack que já estava instalado: `[run: x]`, `{!!str if: x}` e `"\x69f"` viram a chave `if`; `-\tif`, `if\t:` e `?\tif` são recusados, por isso não viraram achado. O validador de workflows e os varredores de segredo e de SAST não estão no PATH (lacuna). Nenhum deles se aplica a este delta.
