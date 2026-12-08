---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: 45e65e9d23ddc2feff7df3077185ed75f18c0ce1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1319, cartão A3), volta 2

Gatilhos: controle do Forge (`bin/forge-mutante --cobertura`, analisador de entrada que decide o rc da guarda sem mutante).

Delta lido (`forge-check parecer delta`, `d0759676..45e65e9d`): no domínio, `bin/forge-mutante` (`CHAVE_DE_GUARDA`, `CHAVE_EM_FLUXO`, `COMENTARIO`, `guardas_do_yaml`, a ajuda) e `skills/qa-testing/referencia.md`. A rodada anterior fica no git.

- ci: PR 1319 no head 45e65e9d, todos os checks verdes, salvo o `bateria (espera parecer)`, que espera este parecer: verde

## Estado dos achados anteriores
- A4 (fechado) `[run: x]` abre o fluxo (`bin/forge-mutante:800`, `[{,\[]`); a S4 sai `sem mutante · .github/workflows/x.yml:10`, rc 1. Testes: `tests/test_forge_mutante.py:1326` (posições "sequência em fluxo" e "2.º item") e `:1342` (S4 literal).
- A5 (fechado) a tag e a âncora no fluxo (S5) e a chave entre aspas duplas com escape (S6, sem decodificar) saem `sem mutante`, rc 1; testes em `:1326` (6 posições × 20 chaves, 48 falhas com o `bin/forge-mutante` de `d0759676`, conferido na cópia própria) e `:1342`.

## O que se confirma no delta
- **Nenhuma combinação escapa:** gerei 840 linhas que o parser da stack lê com a chave `if` ou `run` (3 prefixos de sequência × 11 aberturas de fluxo, aninhadas inclusive × 10 decorações × 2 chaves × 4 caudas de comentário). Todas saem como guarda.
- **O corte do comentário não abre fuga:** ele só age na linha sem aspas. Nessa linha, `#` depois de espaço ou tabulação sempre abre comentário, e a linha que continua um texto entre aspas ou um bloco `|` não tem chave. Nas 4 linhas de comentário sondadas, o parser não vê a chave. O código antigo dava guarda em duas delas (falso positivo), e o novo não dá em nenhuma.
- **O rc só endurece:** nas 840 linhas, nada que era guarda em `d0759676` deixou de ser. A única mudança para o lado de menos guardas é o falso positivo do comentário. A linha de 50 mil `["\a`, a de 40 mil `[? !a` e a de 100 mil `"\` levam 0,03 s ao todo.

## Achados
- A6 (recomendado) bin/forge-mutante:797 · a chave explícita em mais de uma linha escapa: `? "i\` com `f"` na linha de baixo (aspas duplas com escape de quebra; o parser lê `if`) sai `texto sem mutante`, rc 0 (S7). Correção: `? ` seguido de `"` sem fecho na linha, `|` ou `>` é guarda, com teste

## Detalhe dos achados
**A6.** Sondas pelo harness da classe `Cobertura`, trocando o `run:` do passo `a` por:
- S7: as linhas novas `? "i\`, `  f"` e `: github.ref == 'x'`. Esperado: `sem mutante · .github/workflows/x.yml:7`, rc 1. Obtido: `texto sem mutante · .github/workflows/x.yml:7 · ? "i\`, rc 0.
- S8: as linhas novas `? |-`, `  if` e `: github.ref == 'x'`. Mesmo resultado, rc 0.

Nos dois casos, o parser da stack lê as chaves `name`, `if` e `run`. A S7 é a família que o delta declara coberta ("toda chave entre aspas duplas com escape"), só que quebrada em duas linhas. A S8 já escapava antes de `d0759676`, mas a mesma correção fecha as duas.

Caminho de ataque: o mesmo da A5, uma forma deliberada que ninguém escreve por descuido. Severidade baixa, por isso recomendado: volta ao autor antes do merge (`R-SEGURANCA`). Esforço P. Dono: o autor do PR 1319. Na matriz, entra como dimensão nova da família: a chave em mais de uma linha.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Fiz análise estática na cópia própria. Rodei, um por vez, os 4 testes da classe `Cobertura` que o delta toca, todos OK, e as sondas, com o parser da stack que já estava instalado. A suíte inteira fica no CI, verde no head. O validador de workflows e os varredores de segredo e de SAST não estão no PATH (lacuna). Nenhum deles se aplica a este delta.
