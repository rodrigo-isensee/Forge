---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-1
commit: 3020e178d9dea4d5a108477b2c85843f95c11632
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 E1.3809 (PR 1718, três mutantes da rodada diária)

Gatilhos: nenhum tocado diretamente; o diff só muda um teste, uma spec de mutantes e o fragmento. Revisado porque a spec prova guardas do `bin/forge-check`.

**Afrouxamento real: não.** Nenhum controle, regra, limite ou asserção muda. O código de `bin/` e `hooks/` é o mesmo da `develop` (`d7dc896a`), e os dois mutantes declarados equivalentes seguem com os testes citados.

## A declaração esconde entrada perigosa no valor que vai ao shell?
Não. As duas trocas tiram só o teste de valor ausente; a validação da forma fica nas duas.

- **Recusa do caminho do repositório de código (`bin/forge-check:12230`):** o valor é ausente ou texto (`:12229`). Ausente, a validação compara o texto `None` com a forma que começa em `/` ou `~`, não casa e recusa antes de procurar `..` (`:11757`).
- **Cópia sugerida (`bin/forge-check:12358`):** ausente ou vazia, também não casa a forma, e a linha com o comando não sai. As condições seguintes (`:12360`, `:12363`, `:12367`) mantêm o próprio teste.
- **Sonda própria:** 111.152 entradas (ausente, vazia, metacaracteres, aspas, quebra de linha, byte nulo, `..`, acento) na função do head: nenhuma diferença entre as formas com e sem o teste, e nenhuma entrada fora da forma aceita.

## Tira a prova de alguma recusa de caminho?
Não. O que barra a entrada perigosa segue provado por mutantes que não são equivalentes:

- caminho fora da forma de shell: `tests/mutantes/v049-brief-repo-fora-gerador.json:19`, que tira a validação e deixa só o teste de ausente;
- cópia fora da forma no comando: `tests/mutantes/v049-brief-repo-fora-gerador-2.json:73`, morto no CI deste head;
- caminho relativo: `test_caminho_relativo_recusa_mesmo_sendo_repositorio` segue na suíte, sem mudança.

A declaração também não fica cega: com `testes` citados, a ferramenta roda o mutante e reprova a spec se um teste o matar (`bin/forge-mutante:1621-1623`). No CI deste head os dois saíram `equivalente`, e os outros seis da spec, mortos.

## O teste do arquivo sem frontmatter
Fica mais forte. A busca do veredito só lê arquivo que cita o sha revisado (`bin/forge-check:3793` e `:3804`); a nota antiga não o citava, e a proteção de `:3806` nunca era exercida. Agora é, e a asserção é a mesma.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui: o teste mudado e o módulo do gerador do brief, OK, e a sonda acima. No CI do head: suíte 10/10, instalação, catraca e mutação da spec do diff verdes.

Lacuna: o mutante do arquivo sem frontmatter (`tests/mutantes/v0457-escopo-ponto-4.json:36`) não roda no CI deste PR, e a ferramenta o recusou aqui por carga da máquina, em duas tentativas. Que o teste cai com ele foi conferido só por leitura; confirma-o a rodada diária que o sortear. Varredura de segredo e de dependência à parte: não se aplica.

- ci: 3020e178d9dea4d5a108477b2c85843f95c11632 verde
