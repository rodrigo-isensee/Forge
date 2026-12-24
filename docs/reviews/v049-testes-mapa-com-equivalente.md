---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-testes-mapa-com-equivalente
commit: 5b17b77eb6bcfa72117eec3a8134edd1de28ad4b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-testes-mapa-com-equivalente (PR 1704, E1.3552)

## Achados
- A1 (recomendado) bin/forge-testes:666 · a docstring cita o `validar` do forge-mutante, mas a função se chama `validar_spec` (bin/forge-mutante:406); quem buscar o nome para manter o limite em par não o acha
- A2 (recomendado) bin/forge-testes:668 · o limite de 20 caracteres repete o de bin/forge-mutante:445 e nenhum teste compara os dois; um teste que passe os mesmos casos por `validar_spec` e por `equivalente_sem_testes` acusaria a divergência

## Parecer
Aprovado. O diff faz o que o item pede e nada mais: 10 linhas novas e 2 trocadas em `bin/forge-testes`, um comportamento.

**A marca é a mesma do `bin/forge-mutante`?** Sim. Comparei `validar_spec` e `equivalente_sem_testes` em 14 valores de `equivalente`, num mutante sem `testes` e válido no resto: 19 e 20 caracteres, só espaços, espaços nas pontas, espaço não separável, caractere de largura zero, acentos, vazio, nulo, booleano, número, lista e objeto. Os dois concordam nos 14. O mapa não confere as outras chaves do mutante; isso cabe ao `forge-mutante`.

**O limite escrito nos dois arquivos é aceitável?** Sim, como recomendação e não bloqueio. Se o limite subir só no `forge-mutante`, a spec é mapeada, mas o `test_forge_mutante`, que confere toda spec, entra sempre na seleção (`modulos_do_novo`). Se descer só lá, a spec volta à suíte completa. Nos dois casos o erro cai para o lado seguro.

**Há afrouxamento real?** Não. Nenhuma regra, trava ou teste protegido muda. O que encolhe é a seleção local das specs com equivalente sem `testes`; a suíte inteira segue no CI do PR. Mutante comum sem `testes`, equivalente falso, spec só de equivalentes, lista vazia e valor malformado seguem sem mapa.

**Métrica medida por mim** nas 2.077 specs do head, com o `forge-testes` da base e o do head: sem mapa, 21 na base e 1 no head (`v0478-fechar-checks.json`, que o PR declara). Mudaram 20 specs, todas de sem mapa para mapeadas; nenhuma que já tinha mapa mudou.

**Testes e mutação:** os 5 testes de `SpecComEquivalente` passam na minha cópia. No job de mutação do CI, os 7 mutantes de `tests/mutantes/v049-testes-mapa-com-equivalente.json` morreram, o que fecha a pendência que o autor declarou no PR. O merge da `develop` não alterou o código, o teste nem a spec do item.

- ci: 5b17b77eb6bcfa72117eec3a8134edd1de28ad4b verde

Run 51508439527, concluído com sucesso neste commit; só o check `bateria (espera parecer)` está pendente, à espera dos pareceres.
