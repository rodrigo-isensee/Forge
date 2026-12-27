---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-forge-init-destino
commit: a8960524f964bcb97091c73d8160e8cdd93d1fd8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049 (E1.4076, PR 1828, volta E1.4064)

- ci: a8960524f964bcb97091c73d8160e8cdd93d1fd8 verde

Run 52051209839 (head a8960524): suíte 10/10, mutação das duas specs do diff, instalação, teto de pulados, verificações longas e python 3.14 verdes; catraca e catraca (conferência) verdes; pendente só `bateria (espera parecer)`.

## Escopo conferido
Só o delta `9f307710..a8960524` (`forge-check parecer delta`), por instância que não escreveu o código: fragmento do changelog, spec nova de mutação e um teste novo. O `bin/forge-init` não mudou desde o parecer anterior, que aprovou o diff inteiro em 9f307710 e continua valendo para o código.

- Achado A2 do parecer anterior: fechado. `changelog.d/v049-forge-init-destino.md:3` diz que o hook ativo por link passa a contar como ativo, que o comando avisa e que não o desliga; é o que `test_hook_ativo_por_link_continua_ligado` prova.
- Achado A1 do parecer anterior: fora deste PR, segue na segunda parte do cartão.

## Testes e mutantes
Em pasta descartável e com HOME falso:
- `python3 -m unittest tests.test_forge_init_destino`: no head, 8 testes, OK. Contra o `bin/forge-init` da base, 4 dos 8 falham, como o PR declara, e o teste novo é um deles (código 0 onde se espera 2).
- O teste novo prova o que diz: com `bin/forge-init:52` procurando o repositório pelo caminho digitado, e não pelo real, só ele falha; os outros 7 passam. A guarda não tinha teste antes desta volta.
- `tests/mutantes/v049-forge-init-destino-2.json`: no log do CI, os dois mutantes morreram (`bin/forge-init:52`, a procura pelo caminho real, e `bin/forge-init:64`, a subida por todas as pastas do caminho).

## Sondas

## Parecer
Aprovado no head a8960524. A volta só acrescenta prova e registro, sem mudar o comportamento, e não traz achado novo.
