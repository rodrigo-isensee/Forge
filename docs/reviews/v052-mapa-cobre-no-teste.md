---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-cobre-no-teste
commit: 0e7c9eb2998ed1818951fa5c88eb5dbf694df31f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, o módulo de teste declara em `COBRE` o que cobre (E900.98, PR 1746)

## Achados

- A1 (recomendado) bin/forge-testes:469 · o `planejar` ganha uma leitura de todo `tests/`; no plano de um hook ela passa de 1 para 2 (medido). Reaproveitar os textos já lidos e filtrar por `\bCOBRE\b` na linha 547: 2 dos 4 módulos que hoje chegam ao `ast` só têm a palavra dentro de outro nome.
- A2 (recomendado) bin/forge-testes:948 · acima do limite local, o corte segue só o teste do arquivo e o `MAPA`: quem trocar uma linha do `MAPA` por `COBRE` perde esse módulo no envio local. Somar quem declara à parte `regra`, antes de trocar regra existente por declaração.
- A3 (recomendado) bin/forge-testes:12 · o `--help` descreve o plano sem citar o `COBRE`; o autor só o descobre pelo aviso ou pelo comentário no código. Uma linha no texto de uso basta.

## Parecer
Aprovado, sem bloqueante.

afrouxamento real: não. Nenhuma regra, teste ou guarda sai, e a declaração só soma módulos à regra que já vale. O único plano que pode encolher é o do caminho de `bin/`, `hooks/` ou `scripts/` sem regra nem convenção: declarado, ele deixa a suíte completa local e passa ao plano dirigido, como já ocorre com uma linha nova no `MAPA`. Nenhum módulo declara nada hoje, as exceções da convenção seguem na suíte completa e o CI do PR roda a suíte inteira.

**Algum teste sai do plano de hoje?** Não. Comparei o script da base com o do head, na mesma árvore, em 551 caminhos: os dois planos de cada um, o padrão e o `--afetados`, são iguais. Foram todos os de `bin/`, `hooks/`, `scripts/`, `agents/`, `stacks/`, `.github/`, `.githooks/` e da raiz, mais uma amostra de `tests/`, `skills/`, `docs/` e `templates/`.

**A leitura do `COBRE` está clara e no lugar certo?** Sim. São quatro funções curtas ao lado da convenção de nome, sem importar nem rodar o módulo. O malformado erra para o lado seguro: o módulo entra em todo plano e não vale como regra. O caminho errado, que sumiria calado, é reprovado pela conferência em `tests/test_testes_tocados.py`.

**O tempo a mais é aceitável?** Sim. Medi, em CPU, cerca de 0,03 s para ler os 479 módulos e 0,06 s para o `ast` em 4 deles, o que combina com o 0,11 s do autor. Não refiz a medida de relógio. Há leitura repetida a tirar (A1), mas o ganho é pequeno e não segura a entrega.

**As três specs e a spec antiga cabem na entrega?** Sim. São 22 mutantes em arquivos de até 8, como a prática pede, para um diff com várias condições novas. Li os 22: cada um troca uma condição diferente e cai no teste declarado pelo motivo que a guarda descreve. A troca na spec `tests/mutantes/v047-mapa-testes-2.json` só acompanha a linha mudada: segue tirando a regra do caminho e mantém o que é novo. Os quatro jobs de mutação do CI passaram neste commit.

**Código:** 51 linhas somadas em `bin/forge-testes`, um comportamento só, com medida, critério de reversão e fragmento.

**Testes rodados aqui:** `tests.test_mapa_calculado`, `tests.test_testes_tocados.CobreDeclarado` e `tests.test_testes_tocados.QuemImporta`, 21 testes, OK. Suíte e mutação lidas do CI.

- ci: 0e7c9eb2998ed1818951fa5c88eb5dbf694df31f verde
