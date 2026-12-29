---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-trocas-b
commit: 3e29ba703c773be30a7ab82f55b2060b43a378a4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.793 (PR 1959)

## Parecer
Aprovado, sem achados. As 203 trocas acusam o trecho que sumiu, e os testes provam o mesmo que provavam.

## A conta, refeita
Script próprio, sem usar o relatório do autor, contra a base ec310651ee0971145502711511a7781c49158944:
- **Árvore sintática:** desfeita a conversão e tirado o `import` do apoio, os 16 módulos são iguais aos da base, um a um. São 203 chamadas a `trocar`.
- **Comentários:** iguais aos da base, fora o do `import` novo.
- **Conteúdo do PR 1955:** os testes são idênticos aos do head 40237616.

## Nada cala o apoio
- Nenhuma chamada tem argumento por nome ou opção extra. O limite de vezes só aparece onde a base já o tinha.
- Nenhuma chamada está dentro de `try` ou de `assertRaises`, que poderiam engolir a falha, e nenhum dos 16 módulos pula teste.

## O que ficou no `str.replace`
São 23 usos, como o PR diz, conferidos por leitura, sem provocar a falta do trecho:
- **Nove de workflow em `tests/test_forge_mutante.py`:** o esperado cita a linha que a troca cria; sem ela, a saída seria outra e o teste cairia.
- **Quatro com `assertIn` ao lado:** a ausência já é acusada.
- **Dez que não montam variante:** limpeza de texto antes de conferir, nome ou caminho de arquivo, endereço, fuso e preenchimento do commit.

## A develop de agora
- Entraram os PRs 1950, 1951 e 1952 (452dacc90991d94bc382e593d6355266ce1d77e5). Nenhum arquivo em comum com este PR, e a junção de ensaio sai sem conflito.
- O CI deste head começou antes deles, e eles mudam `bin/forge-mutante` e `bin/forge-check`, que módulos deste PR exercitam. A junção ainda não rodou em teste; o CI com a develop dentro, na hora do merge, cobre isso e a ordem com o PR dos lotes 2, 3 e 5.

## Provas
- **Na máquina, no head revisado:** `tests/test_proximo.py` 44 e `tests/test_forge_pareceres.py` 250, todos OK. A suíte e a mutação são as do CI.

afrouxamento real: não. Nenhuma asserção, valor esperado ou caso saiu; a única diferença de comportamento é o teste falhar quando o trecho não existe ou é vazio.

- ci: 3e29ba703c773be30a7ab82f55b2060b43a378a4 verde
