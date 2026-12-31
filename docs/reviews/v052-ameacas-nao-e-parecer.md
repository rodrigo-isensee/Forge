---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-ameacas-nao-e-parecer
commit: d4fd43c997b758b5a5d50316bde042e1383b03c8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, E900.1497 (PR 2054)

Lido: o diff de `8e2891ce5` a `d4fd43c99` (4 arquivos, 16 linhas de código em `bin/forge-check`), o laço de `linhas_de_entrega` em volta da mudança e o leitor `ler_frontmatter`.

## Parecer
Aprovado, sem achados.

afrouxamento real: não. A conferência passa a aceitar um caso que a develop recusava: o modelo de ameaças comum, declarado no brief selado e sem linha `parecer:`. Era falso positivo. Nenhum parecer deixa de ser cobrado, e nenhuma regra, asserção ou guarda saiu. O rótulo é pedido só porque o PR toca um arquivo de controle.

## O que foi conferido
- **Só o declarado sai:** a função exige prefixo exato da pasta, declaração no brief, arquivo fora dos já conferidos, modo 100644 e texto sem linha `parecer:`. Sem declaração, o tipo de parecer fica e a recusa é a de antes.
- **Seguem recusados, com teste:** parecer gravado na pasta (também com CR, outra caixa ou byte nulo), link, executável, nome parecido, arquivo fora do brief, conferido e reescrito, reprovado movido e falha do git.
- **Busca mais ampla que o leitor:** `ler_frontmatter` só aceita `parecer:` minúsculo no começo da linha; a expressão do `git grep` cobre isso e mais. Um parecer que o Forge leria não passa por ela.
- **Falha fechada:** só a saída 1 do `git grep` (leu e não achou) isenta; o arquivo ausente ou apagado não tem modo e segue cobrado.
- **Pasta dos aceites:** a constante também a contém, mas o laço já lhe tirava o tipo; nada muda.
- **Condições do `bin/forge-check`:** 4955 na base e 4960 no head, contadas com as funções do próprio `forge-mutante`; o teto é 5000.
- **O que falta para o cartão:** está no corpo do PR (a lista única do que é parecer e o modelo não declarado com registro de autoria). O código não traz nenhum dos dois pela metade.

## Sondas à mão, em pedido fictício
- Reprovado movido para a pasta do modelo sem a linha `parecer:`: a conferência segue com saída 1, por `parecer reprovado de seguranca escondido`.
- Modelo apagado no head e nome que não existe: não isentos.
- Nome com `*`, `:`, espaço e colchetes: lido como literal, isento só quando declarado.

## Testes
- Classe `ModeloDeAmeacasNaoEParecer`: 12 testes, OK, na cópia de revisão.
- Mutação: check `mutação (specs do diff)` do CI, verde no mesmo head.

- ci: d4fd43c997b758b5a5d50316bde042e1383b03c8 verde
