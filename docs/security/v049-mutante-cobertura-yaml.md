---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: 127213e137c1dacac01776547e5f8d69b5008b0a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1319, cartão A3), volta 3

Gatilhos: controle do Forge (`bin/forge-mutante --cobertura`, analisador de entrada que decide o rc da guarda sem mutante).

Delta lido (`forge-check parecer delta`, `45e65e9d..127213e1`): no domínio, só `bin/forge-mutante` (`CHAVE_DE_GUARDA`, `CHAVE_EM_FLUXO`, `TAG_LARGA`, `guardas_do_yaml`). Os testes e os JSON de mutantes ficam fora do domínio. A rodada anterior fica no git.

- ci: PR 1319 no head 127213e1, todos os checks verdes, salvo o `bateria (espera parecer)`, que espera este parecer: verde

## Estado dos achados anteriores
- A6 (fechado) a S7 (`? "i\` e, abaixo, `f"`) e a S8 (`? |-` e, abaixo, `if`) saem `sem mutante · .github/workflows/x.yml:7`, rc 1 (`bin/forge-mutante:799`, ramo `(?(1)...)`). Teste em `tests/test_forge_mutante.py:1355`: 5 formas no bloco, 1 no fluxo e 3 legítimas que seguem rc 0. Rodei esse teste e o de `:1370`, um por vez, e os dois passaram.

## O que se confirma no delta
- **O rc só endurece.** Comparei `guardas_do_yaml` de `45e65e9d` com a de `127213e1` em 18.4 mil linhas geradas: 240 de chave em mais de uma linha, 108 de fluxo em mais de uma linha, 7.020 de fluxo numa linha e 10.816 com tags e âncoras que contêm `{`, `}`, `[`, `]`, `,`, `:`, `?`, `#` e aspas. Nenhuma linha que era guarda deixou de ser. A releitura com `TAG_LARGA` mantém o que o PyYAML lê com a tag passando pela vírgula.
- **As linhas de fluxo que deixaram de ser guarda não abrem fuga.** Nenhuma linha do gerador que o PyYAML lê com `if` ou `run` saiu de guarda. As que o autor relata são linhas que o PyYAML recusa.
- **Não há caso quadrático novo.** Testei 11 linhas adversariais de 40 mil repetições cada (`? "\` em fluxo, `"a\\`, `!a` com e sem vírgula, `[!a` aninhado, `&a !b` antes de `"\x`, `? !a,` antes de `|`, `[? !a`). A mais lenta levou 0,04 s.

## Achados
- A7 (recomendado) bin/forge-mutante:799 · a chave explícita com a linha do `?` sem chave (`?`, `? &a`, `? !!str`, `? # c`) e o `if` na linha de baixo escapa: o parser lê `if` e sai `texto sem mutante`, rc 0 (S9 a S11). Correção: `?` só com tag, âncora ou comentário até o fim da linha é guarda, com teste

## Detalhe dos achados
**A7.** Sondas pelo harness da classe `Cobertura`, trocando o `run:` do passo `a` por três linhas novas (a do `?`, a da chave recuada e `: github.ref == 'x'`). O PyYAML lê as chaves `name`, `if` e `run` nos três casos.
- S9: `?` e, abaixo, `if`. Esperado: `sem mutante · .github/workflows/x.yml:7`, rc 1. Obtido: `texto sem mutante · .github/workflows/x.yml:7 · ?`, rc 0.
- S10: `? &a` e, abaixo, `if`. Obtido: `texto sem mutante · ... · ? &a`, rc 0.
- S11: `? # c` e, abaixo, `if`. Obtido: `texto sem mutante · ... · ? # c`, rc 0.

O gerador acha 66 fugas dessa forma, com 15 sem nada depois do `?` e as outras com `&a`, `!!str`, as duas juntas ou comentário. A chave pode vir sem aspas, entre aspas simples, entre aspas duplas ou como `run`. Essa forma é YAML 1.2 válido, então o parser do Actions também lê `if`. É a mesma dimensão da A6 (a chave em mais de uma linha), que o delta declara coberta em `bin/forge-mutante:797` e em `guardas_do_yaml`. A fuga já existia em `45e65e9d`.

Caminho de ataque: o mesmo da A6, uma forma deliberada que ninguém escreve por descuido. Severidade baixa, por isso recomendado: volta ao autor antes do merge (`R-SEGURANCA`). Esforço P. Dono: o autor do PR 1319.

Cartão, fora do delta e sem bloquear: o PyYAML lê `?` colado à chave no fluxo como indicador de chave (`- {?if: v}` é `{'if': 'v'}`), e a linha sai `texto sem mutante`, rc 0 (S12). A forma já escapava em `45e65e9d`. O YAML 1.2 e o parser do Actions leem `?if` como texto, então o Actions não vê guarda. Já a chave sem valor (`{if}`, `{x: 1, run}`) vira null, sem conteúdo de guarda, e não entra.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Fiz análise estática na cópia própria e sondas com o PyYAML 6.0.3, que já estava instalado. A suíte inteira fica no CI, verde no head. O validador de workflows e os varredores de segredo e de SAST não estão no PATH (lacuna). Nenhum deles se aplica a este delta.
