---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-cobertura-preparo
commit: 3039340bf5d9d83e96468014edc387264b895610
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049 (E1.1392, PR 1385, MUTANTE-COBERTURA-POR-OPERANDO, P1a: preparação sem crédito)

- ci: 3039340bf5d9d83e96468014edc387264b895610 verde
- run do CI: 48572409361 e catraca 48572409526, todos pass no sha revisado; pendente só `bateria (espera parecer)`; jobs de push na develop pulados
- mutação oficial (Controlador, rev 3039340bf5d9): `/root/.forge-contrib/mutante-1385-a.log` M1 a M4 morreram (bin/forge-mutante:661, 668, 670, 804); `/root/.forge-contrib/mutante-1385-b.log` M57 a M61 e M63 morreram, o M61 trocado na linha 804

## Parecer
Aprovado no head 3039340b. O patch faz o que o E1.1382 pede, nem mais nem menos: `inicios_das_linhas`, `intervalo`, `nos_de_condicao`, `condicoes` com a árvore recebida, `folhas` iterativa, `descontar_editadas` devolvendo os pares, o teto pela soma das folhas e a docstring do uso (L85). Nenhum operando ganha crédito: o veredito só muda no ramo do `raise` do teto.

O teto só aperta. Fora de `and`/`or` a `folhas` devolve o próprio nó (1 por condição), então a soma é sempre maior ou igual ao `len` antigo; abaixo de 5000 operandos o veredito não muda, e acima passa a sair 2 onde antes podia passar (T6, S-A3a). O T6 prova os dois lados da borda (5001 sai 2, 5000 sai 1), em subprocesso com `-I` e ambiente limpo. A `condicoes` refatorada devolve as mesmas tuplas na mesma ordem (ordem por linha e coluna equivale à ordem por byte inicial).

Guardas do diff: `arvore or` (M1), `while pilha` (M2), `isinstance(n, ast.BoolOp)` (M3), a soma do teto (M4) e o `max` do teto (M61, de/para seguindo a linha nova); um mutante por linha, todos mortos pela mutação oficial. Âncoras únicas no arquivo (`grep`). Mapa do `bin/forge-testes` e os dois testes do `test_testes_tocados` acompanham o módulo novo. Fragmento em `changelog.d/`.

Testes: rodei só o módulo novo (`tests.test_cobertura_por_operando`, 2 testes, OK em 2,0 s); a suíte fica no CI verde acima. Tamanho: cerca de 50 linhas de código em `bin/forge-mutante`, um comportamento (o teto), abaixo de 150.

## Achados
- A1 (recomendado) bin/forge-mutante:788 · `descontar_editadas` passa a devolver os pares, mas o único chamador (L810) os descarta e nenhum teste confere o valor devolvido; o P1b, que os usa, deve trazer o teste do retorno (par de mais nomes em comum, cada velha num par só).
- A2 (recomendado) bin/forge-mutante:804 · o teto percorre a árvore de novo com `nos_de_condicao(a)`, já feito dentro de `condicoes`; no P1b, guardar os nós uma vez evita o segundo `ast.walk` por lado em arquivo grande.
