---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-parecer-lista-unica
commit: 193f1a91d8682851e83a6155c5fd2cbcd9165b59
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, uma lista só do que é parecer (PR 2065, E900.1551 e E900.1561)

- ci: 193f1a91d8682851e83a6155c5fd2cbcd9165b59 verde

## Achados
- A2 (recomendado) bin/forge-placar:115 · a lista própria diz ser a do forge-check e nenhum teste a compara; o mesmo vale para scripts/promover-homolog.py:55. Cartão para lerem a do forge_pareceres ou entrarem no teste

## Parecer
**Aprovado, com uma recomendação.** O A1 da primeira rodada está fechado.

afrouxamento real: nenhum. Nenhum portão sai nem deixa de ser exigido, e nada que a base recusava na conferência da entrega passa a ser aceito.

## Primeira rodada, sobre 2e87e62ab2642fadb74d37e0bc8e81542d5186b0
Lido: o diff inteiro contra `e7d32572851e56fab975df0e59b2355de2c3fe71` (11 arquivos, 2 commits), a conferência da entrega que ele muda e os usos das listas no hook, na catraca e no pre-push. Aprovado com o A1 (a frase do PR sobre não aceitar nada novo tinha uma exceção estreita) e o A2, os dois recomendados.

### O que foi conferido
| Ponto | Resultado |
|---|---|
| modelo de ameaças novo, fora do brief, com registro de autoria | na base saía como parecer de segurança; agora sai como fora do declarado e reprova, nas etapas de código, QA e PR |
| modelo declarado no brief | segue aceito pelo brief, e não como parecer |
| o que está à frente do remoto | o `e_parecer` aceita um subconjunto do que a regra antiga aceitava; a recusa da pasta `_*` ficou |
| autoria no hook | as mesmas quatro pastas; a entrada dos aceites já cabia em `docs/security/` |
| nomes retirados do `forge-check` | nenhum uso restante no código |

### Listas que ficaram separadas
O motivo está no código e é real: `LIVRES` soma o quadro e a UX; a linha de CI por descendente não aceita `docs/devops/`; o mapa por tipo responde de que portão é a pasta; no hook, carregar o módulo custa passos em toda decisão. As duas do A2 não têm esse motivo, e o PR já declara que ficaram fora.

### A cópia do hook
O teste acusa a divergência: com uma pasta nova no módulo, e com uma pasta a mais ou a menos em cada uma das quatro listas do hook, ele falhou em todos os casos. Sem mudança, passa.

## Segunda rodada, sobre 193f1a91d8682851e83a6155c5fd2cbcd9165b59
Delta lido: `2e87e62ab2642fadb74d37e0bc8e81542d5186b0..193f1a91d8682851e83a6155c5fd2cbcd9165b59`, 1 commit, 5 arquivos.

### A1: fechado
- No código, o parecer trazido e a remoção em arquivo registrado voltam a ser decididos nas mesmas condições e na mesma ordem da base. Só o último caso, o do rótulo de parecer, ganhou uma condição a mais, o `e_parecer`. O arquivo que não a cumpre segue para regras que já existiam, e a base o aceitava: o resultado só pode ser igual ou mais restrito, em qualquer etapa.
- Em teste, `VereditoPorEtapa` fixa 13 casos nas seis etapas, e a frase do PR agora confere.

### `--desde` e commit de squash
O autor não os comparou. Não impede a aprovação, porque a ordem das condições não depende do intervalo. Comparei mesmo assim a base e este head, com os 13 casos do teste, com e sem declaração no brief e com e sem os pareceres aprovados: 364 comparações, 273 iguais, 91 mais restritas e nenhum aceite novo.

### O aperto a mais: modelos `_*.md`
Não atrapalha fluxo de hoje.
- Com linha removida, o modelo já dependia do brief na base. Muda só a edição que apenas acrescenta linhas: ela passa a precisar da declaração.
- Os briefs que mandam mudar esses modelos já os declaram na linha `arquivos:`.
- `templates/projeto/` não é pasta de parecer e não muda. Na `merge-integracao` com os pareceres aprovados, o acréscimo no modelo segue aceito.
- O modelo não é parecer de ninguém, e a regra fica igual à do `e_parecer` nos outros usos.

### Testes e CI
- 148 testes dos módulos e classes que o delta toca: OK.
- `forge-mutante --cobertura` contra a base: toda condição mudada tem mutante declarado. As quatro specs do diff passaram no CI.
- CI neste head, lido às 21:43: suíte 3.12 (10 partes), instalação, mutação e conferência da catraca verdes. Pendentes, só os que esperam parecer ou rótulo.
- Junção com a `develop` de agora: sem conflito de texto.
