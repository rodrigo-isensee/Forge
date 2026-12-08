---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: dea12bd2b365eeed4ebaf87bcc02df0030bc288c
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1319, cartão A3), volta 4

Gatilhos: controle do Forge (`bin/forge-mutante --cobertura`, analisador de entrada que decide o rc da guarda sem mutante).

Delta lido (`forge-check parecer delta`, `127213e1..dea12bd2`): no domínio, só `bin/forge-mutante` (`CHAVE_DE_GUARDA`, `TAG_LARGA` e a coluna do `?` em `guardas_do_yaml`). Os testes e os JSON de mutantes ficam fora do domínio. A rodada anterior fica no git.

- ci: PR 1319 no head dea12bd2: a suíte (10 partes), a instalação e a catraca estão verdes; `bateria (pareceres)` e `bateria` estão vermelhos à espera dos pareceres do head

## Estado dos achados anteriores
- A7 (fechado) as sondas S9 a S11 da volta 3 agora saem `sem mutante · .github/workflows/x.yml:7`, rc 1 (`bin/forge-mutante:800`, grupo `abaixo`). O teste `tests/test_forge_mutante.py:1370` passou quando o rodei sozinho. O fuzz do autor (`fuzz2.py`, outra semente, 8.407 casos) e o meu, de várias linhas (15.091 casos, com tab, `- - ?`, comentário e linha em branco entre o `?` e a chave, e chave em duas linhas), dão 0 fugas e 0 perdas.

## Achados
- A8 (bloqueante) bin/forge-mutante:800 · tempo quadrático novo: `?` (ou `? &a`, `? !a`, `- ? &a`) seguido de N espaços e um texto que não é chave. O `[ ]+` volta um espaço por vez e o grupo `abaixo` relê o resto da linha. Com 20 mil espaços, 6 s por linha (S13); `127213e1` leva 0,002 s
- A9 (bloqueante) bin/forge-mutante:809 · o rc afrouxa: sem o `&` em `TAG_LARGA`, a linha `- {&a,b !a,&b !a,b run: v}` deixa de ser guarda. O PyYAML lê a chave `run` (tag `!a,b`), e `127213e1` a pegava (S14). O fuzz de fluxo acha de 4 a 8 perdas a cada 26 mil linhas

## Detalhe dos achados
**A8.** Correção mínima: quantificadores possessivos em `bin/forge-mutante:800`, `(\?(?:[ ]++|$))?(?:[!&]\S*[ ]++)*`, mais um caso de tempo no teste de `:1392`. Na cópia de rascunho, com 100 mil espaços, isso levou 0,006 s, e os dois fuzzes de várias linhas seguem com 0 fugas e 0 perdas em relação ao head. Caminho de ataque: quem escreve o YAML do diff trava a checagem local e o CI. O limite é `MAXIMO_DO_ARQUIVO` (1 MiB), e a falha é fechada (o job vence o tempo e fica vermelho). Severidade baixa, esforço P, dono: o autor do PR 1319.

**A9.** A releitura com `TAG_LARGA` toma o `!` de um escalar simples (`b !a`) por tag e engole a `,&b` que separa a chave. A versão antiga pegava esses casos por acaso, porque trocava também o `&a,b`. Correção mínima: em `bin/forge-mutante:832`, somar uma terceira releitura com a troca antiga, `CHAVE_EM_FLUXO.search(re.sub(r"(?<![^\s{,\[])[!&]\S*", "!", util))`, para que o rc só endureça, e pôr a S14 no teste. Na cópia de rascunho, o fuzz de fluxo dá 0 perdas em 3 sementes (78 mil linhas) e o de várias linhas segue com 0 e 0. Caminho de ataque: o mesmo da A6, uma forma deliberada que tira a guarda da exigência de mutante. Severidade baixa, esforço P, dono: o autor do PR 1319.

Cartão, fora do delta e sem bloquear: as linhas de fluxo com `!` num escalar simples antes da chave (`- {x !a,&b !a,b run: v}`) escapam em `127213e1` e no head, de 7 a 8 a cada 26 mil linhas, e a correção da A9 não as fecha. Também já existia antes: o `?` seguido de tabulação não é lido como indicador, mas o PyYAML recusa essa forma, e não provei que o Actions a aceite.

## Sondas
- S13 · python3 -c 'm.guardas_do_yaml(["? &a" + " " * 20000 + "x"], {1})' (m = bin/forge-mutante no head) · espera: menos de 0,01 s, como em 127213e1 (0,002 s) · obtido: 5,9 s; com 10 mil espaços, 1,5 s
- S14 · m.guardas_do_yaml(["- {&a,b !a,&b !a,b run: v}"], {1}) · espera: guarda (PyYAML lê a chave run, tag !a,b; 127213e1 dá True) · obtido: [] (o head dá False)

## Riscos aceitos e ferramentas
Nenhum risco aceito. Fiz análise estática na cópia própria e sondas com o PyYAML, que já estava instalado. Rodei sozinho só o teste novo do delta. A suíte inteira fica no CI. O validador de workflows e os varredores de segredo e de SAST não estão no PATH (lacuna), e nenhum deles se aplica a este delta.
