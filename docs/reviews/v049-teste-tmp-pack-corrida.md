---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-tmp-pack-corrida
commit: a138460e8a0f3837fcf6e47f66bd45babe42987a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, o teste da sobra do git espera o cabeçalho (E1.4126, PR 1837)

## Parecer
**Aprovado**, sem achados. A espera pelos 12 bytes fecha a corrida, e nenhum teste prova menos que antes. Só mudam o auxiliar `index_pack` e o fragmento do changelog.

afrouxamento real: não. Nenhuma asserção saiu; a do auxiliar ficou mais estrita.

- ci: a138460e8a0f3837fcf6e47f66bd45babe42987a verde

Run 52113022120: as 10 partes da suíte, a instalação e a catraca verdes, com o git 2.56.1. O job de mutação passou sem rodar mutante (`sem spec de mutação no diff: nada a provar`): os 34 mutantes mortos do corpo do PR são relato do autor, não conferido aqui.

### A corrida fecha?
Sim. Sonda fora do repositório, com o git de verdade (2.53.0) e o cabeçalho entregue com 0,5 s de atraso:

| Versão do teste | A2.2 | A2.7 | A2.10 | Arquivo depois do auxiliar |
|---|---|---|---|---|
| Base (4609186391) | passa | falha, sem a frase `aberto pelo processo` | falha, idem | 12 bytes, idade 0 dia |
| Head | passa | passa | passa | 12 bytes, idade 3 dias |

A falha da base é a descrita no PR. No head, a idade de 3 dias se manteve por 0,8 s depois do auxiliar: o git não grava mais nada enquanto espera o resto do pack.

### Algum teste ficou mais frouxo?
Não. `gravados == [12]` ainda exige um arquivo novo só, como o `len(novos) == 1` de antes, e agora também o tamanho. As asserções dos três testes não mudaram. O A2.2 ficou mais forte: na base ele passava mesmo com o arquivo do git novo demais para ser conferido.

### E se o git não gravar?
Com o cabeçalho nunca entregue, os três testes falham no próprio auxiliar, depois da espera, com `Lists differ: [0] != [12]` na linha `assertEqual(gravados, [len(cabecalho)])`. Os números são os bytes gravados e os esperados: dá para ver a causa sem confundir com defeito da limpeza.

### O que foi conferido
- `tests/test_forge_copia_tmp_pack.py` no head: 30 testes verdes, em 6 rodadas, com a máquina carregada (carga de 15 a 20).
- Nomes, duplicação e regras com ID: sem ressalva.
