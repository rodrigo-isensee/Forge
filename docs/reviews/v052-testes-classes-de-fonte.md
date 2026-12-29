---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-classes-de-fonte
commit: 709aa9bb31e15528ae3fbe3783997da2350a316b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v052, o corte local mantém as classes que varrem a fonte (E900.564, PR 1918)

## Parecer
Aprovado, sem achado.

afrouxamento real: não. A mudança só acrescenta classes ao plano já cortado (`plano |= ...`, última linha de soma do `corte_local`). O limite de 1.000, a decisão de cortar, a catraca e os hooks seguem iguais, e nenhum teste ou guarda sai.

**1. O plano só cresce?** Sim. Pela leitura, a chamada nova vem depois de todas as escolhas do corte, então não tira vaga de nenhum módulo. Por sonda, comparei o `corte_local` do head com ele mesmo sem a chamada nova:

| Entrada | Casos | Perderam teste | Ganharam algo fora das quatro classes |
|---|---|---|---|
| Um caminho por vez: todos de `bin/`, `scripts/`, `hooks/`, `.githooks/` e `.github/workflows/`, e um de cada outra pasta | 249 (185 cresceram) | 0 | 0 |
| Os 8 diffs do mapa, sobre a árvore do head | 8 | 0 | 0 |

Nos 8 diffs, a classe que reprovou no CI estava fora do plano antes e está dentro depois. A sonda usa a lista de arquivos do mapa, que omite `changelog.d/` e specs de mutante.

**2. Custo local.** São 17 testes a mais, no máximo (3, 8, 3 e 3 por classe), contados no head; nos 8 diffs, de 3 a 17. O tempo é a medida do autor do mapa, 13,2 s com load 25: não a refiz, porque o brief limita o teste local a um módulo. As classes rodam num grupo próprio, em série, e os módulos inteiros continuam em paralelo.

**3. Guardas e mutação.** As condições de `classes_de_fonte` e a chamada no corte têm mutante em `tests/mutantes/v052-testes-classes-de-fonte.json`, cada um com teste de comportamento. O job da mutação dessa spec passou no commit revisado. O teste sobre o repositório real acusa a classe renomeada, que de outro modo sumiria do plano em silêncio.

**4. Código e escopo.** Um comportamento, 20 linhas novas em `bin/forge-testes`, nomes e forma iguais aos das `VARREDURAS`, texto de uso e fragmento atualizados. O corpo do PR confere com o diff e traz critério de reversão.

**Testes rodados aqui:** `tests.test_forge_testes_corte_barato`, 15 testes, OK.

**Não verificado:** a saída de cada mutante no log do CI (li só o resultado do job) e a sonda em todos os arquivos do repositório, que não terminou a tempo e foi trocada pela amostra acima.

- ci: 709aa9bb31e15528ae3fbe3783997da2350a316b verde
