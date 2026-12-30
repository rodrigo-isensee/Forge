---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promover-frontmatter
commit: 87dff68494901e8813c1708f3c5c03a0791be3ca
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, a promoção confere o cabeçalho do parecer (PR 1982, E900.924)

- ci: 87dff68494901e8813c1708f3c5c03a0791be3ca verde

## Achados
- A1 (recomendado) scripts/promover-homolog.py:184 · a mensagem não cita separador de linha invisível, recuo, maiúscula nem lista malformada: com CR ou U+2028 dentro de `revisor:`, o `forge-check docs` aceita, a promoção para e o texto não aponta a causa.

## Parecer
**Aprovado, com um achado recomendado.** O parecer aprovado só entra na conta com o cabeçalho sem erro, e o malformado interrompe a promoção.

afrouxamento real: não. O diff só acrescenta recusas: um ramo novo depois de `parecer: aprovado` e uma saída falsa a mais em `frontmatter_limpo`. Nenhum teste, asserção, mutante ou conferência saiu.

### O outro uso de `frontmatter_limpo` continua certo?
Sim. É o ramo do documento anterior ao contrato (`scripts/promover-homolog.py:177`), que sai da conta com `contrato: 0`, sem `parecer:` e com o cabeçalho limpo. A conferência da primeira linha só o estreita: o documento com CR solto depois do `---` de abertura deixa de sair da conta e cai na recusa por falta de `aprovado`. O documento bem formado, inclusive com CRLF, segue fora da conta como antes.

### O critério é o mesmo das outras ferramentas?
Nas formas que o `ler_frontmatter` do `forge-check` recusa, sim. Comparei os dois leitores no head com 14 entradas:

| Entrada | `forge-check docs` | Promoção |
|---|---|---|
| cabeçalho limpo | aceita | aceita |
| CR na primeira linha, BOM, sem fechamento | recusa | recusa |
| CR, FF, VT, NEL ou U+2028 dentro de `parecer:` | recusa, pelo valor | recusa |
| CR, FF, VT, NEL ou U+2028 dentro de `revisor:` | aceita | recusa |

A última linha é a única diferença, e vai no sentido mais estrito. Ela já existia na função (E1.2436) e agora alcança também o aprovado. O caso é raro: contei os 4581 pareceres da árvore do head, 4573 aprovados, e nenhum deles passa a ser recusado.

### A mensagem diz o arquivo e o que corrigir?
O arquivo, sim. O que corrigir, sim para a chave repetida e a linha fora de `chave: valor`; para as outras formas, o texto fica genérico (A1). Não bloqueia: a promoção para do lado seguro e nomeia o arquivo.

### Testes e CI
- `tests.test_promover_homolog`: 92 testes, OK, rodados no head.
- CI do head: concluído e verde, com as 10 partes da suíte, a instalação, a mutação e a catraca. Só resta pendente `bateria (espera parecer)`.
- Mutação: não a rodei nem li o veredito de cada mutante. A prova é o job da spec `tests/mutantes/v052-promover-frontmatter.json`, verde no head.
