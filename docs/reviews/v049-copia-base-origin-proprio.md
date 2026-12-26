---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-origin-proprio
commit: 4cf4be959ad578e00b93d8e748927f73d84efda0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049-copia-base-origin-proprio

Escopo: E1.3994, PR 1821 (corte K1 do cartão COPIA-LEVE-DISCO), delta de `001483881` a `4cf4be959`, por instância que não escreveu o código.

- ci: 4cf4be959ad578e00b93d8e748927f73d84efda0 verde

## Achados
- A1 (recomendado) bin/forge-copia:1974 · falta teste do Ctrl-C no `com_teto`: trocada a condição por `if False`, a interrupção vira rc 124 em vez de subir, e as classes `Principal` e `AtaquesProprio` seguem verdes. O código está certo; falta o teste que segura o `raise`.

## Parecer
Aprovado. O código faz o que o K1 pede: com origin fora do GitHub, a base nasce e anda por um fetch do `.git` do principal, só com o protocolo `file`, e o clone a usa pela mesma lista de URL.

**Caminho do github.com.** Os comandos de rede (`clone` com `--reference-if-able` e `--dissociate`, e o `fetch`) são os mesmos, e a URL do GitHub só chega a eles (`:1993`, `:2129`, `:2137`). A falha de rede não troca de modo. O que muda para o GitHub, tudo dito no corpo do PR:
- com o disco acima do limiar, a base não nasce nem anda (sai 1);
- no teto ou no corte do atalho, morre o grupo inteiro do git;
- a leitura da raiz do repositório tem teto, e sem ela a recusa é própria.

**Queda para a cópia de hoje.** Sem base que valha, `base_conferida` devolve o motivo e o clone segue sem `--reference-if-able`, com aviso, como antes. Base sem nenhuma ref, principal raso, `.git` que não é pasta de verdade, fetch, `fsck` ou config que falha: nenhum deixa base nem `.novo` na criação; na atualização, a base anterior fica.

**Mutantes antigos.** Nas três specs `v049-copia-leve-1`, `-4` e `-6` só mudaram os campos do trecho procurado e da troca; guarda e testes são os mesmos, e cada troca ainda desliga a mesma guarda (recusa por lista, casamento da URL inteira, teto do git, lista no uso da base). Os três jobs de mutação estão verdes no CI.

**Testes que caem sem o código.** Rodei o módulo novo com o `bin/forge-copia` da base (com um `com_teto` vazio, só para o módulo carregar): 82 testes, 87 falhas e 6 erros (contando os subtestes), em todas as classes do modo local. Com o código do PR: 82 testes, OK. Os dois casos que saíram do teste antigo da lista são os previstos na seção 4 do modelo de ameaças e ganharam teste próprio.

**Tamanho.** 150 linhas de código (126 adições e 24 remoções, só em `bin/forge-copia`): cabe no limite de 150, sem linha de exceção no corpo do PR. Não sobra folga: qualquer linha de código a mais neste PR pede corte ou a exceção.

**Mutantes próprios.** Dois, numa cópia descartável, e os dois sobreviveram. Um é o A1. O outro troca `lexists` por `exists` na conferência do `commondir` (`:2003`), só diferente quando ele é link quebrado; não vira achado, porque um link quebrado não serve outro repositório.

**Segurança.** Parecer próprio em `docs/security/v049-copia-base-origin-proprio.md`, aprovado; não refiz.

**Não verificado aqui:** tempo e disco da primeira criação num repositório de mais de 1 GB, já declarado no corpo do PR.
