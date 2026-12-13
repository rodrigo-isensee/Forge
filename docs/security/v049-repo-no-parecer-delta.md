---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-repo-no-parecer-delta
commit: 7918f2e2cee363bafff94099234494e2337fa8c8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (resolver_repo, PR 1437), revalidação

Etapa E1.1894, brief v049-security-engineer-414, head revisado 7918f2e2, base 4c23d947. Volta por delta: lido `forge-check parecer delta` (d196dde9..7918f2e2, igual ao e133f0f1..7918f2e2 do brief, porque e133f0f1 só traz pareceres); no domínio só `bin/forge_repo_codigo.py` (commit 7918f2e2); fora do domínio os mutantes `tests/mutantes/v049-repo-codigo-3.json`, `-4.json` e `tests/test_forge_repo_codigo.py`. Rodada anterior no git (76dbe563).

- ci: 7918f2e2cee363bafff94099234494e2337fa8c8 verde

Contagem por severidade: crítica 0, alta 0, média 0, baixa 0, informativa 2. Veredito: aprovado (nenhum bloqueante).

## Gatilhos
Gatilhos: controle que analisa entrada (linha declarativa do pedido que decide o repositório medido), execução de subprocesso com caminho vindo de entrada.

## Ataques do brief
Sondas com o módulo do head num repositório git descartável da área temporária da sessão.

1. **Refazer S3 (cerca aberta em item de lista):** `- `, `* `, `+ `, `1. `, `1) `, `123456789. ` e `-<tab>` antes da cerca, com crase e til, com info (`bash`), com 3 espaços antes do marcador, sem fechamento, e com a linha de repo como item dentro do bloco: todos `não medido`, rc 0. Item aninhado (`- - `, `- 1. `) com a linha recuada: `não medido`. S3 refeita passa.
2. **Cerca de fechamento com marcador dentro do bloco:** bloco aberto por crase ou til no começo da linha ou num item, com `- `, `* `, `+ `, `1. ` ou `1) ` seguido da cerca dentro dele, e a linha de repo logo depois: nenhuma fecha o bloco, todos `não medido`, rc 0 (`CERCA`, `bin/forge_repo_codigo.py:23`, segue sem marcador no fechamento, `:39` e `:46`). Ataque sem sucesso.
3. **Legítimo depois de cerca de item fechada:** `- ` e `1. ` com a cerca fechada (inclusive por cerca maior) seguidos da linha de repo, simples ou como item: devolvem a raiz, rc 0, sem medida falsa.

Corpus de legítimos refeito: linha simples, item de lista, 3 espaços, depois de cerca fechada, item aninhado com 2 espaços: todos devolvem a raiz, rc 0.

## Achados

## Sondas

## Detalhe dos achados
**A2 da rodada anterior: corrigido** em 7918f2e2 (`bin/forge_repo_codigo.py:24`, `ABRE`, usado em `:41-43`): a entrada literal de S3 dá `não medido`, rc 0; o teste `test_cerca_aberta_em_item_de_lista_esconde_a_linha` traz a mesma entrada e o mutante RC21 a guarda; RC22 guarda o fechamento sem marcador.

**Informativas (sem caminho realista, não bloqueiam):**
- I4 (anterior, sem mudança): quebra por `splitlines` em separador que o markdown não trata como fim de linha; refeito dentro de cerca de item (`- ` e a cerca, `x<U+2028>```<U+2028>Repositório de código: ...`): a linha vale. Não explorável: quem escreve esse caractere no pedido escreve a linha real.
- I6 (nova): `ABRE` (`bin/forge_repo_codigo.py:24`) abre bloco também em item com código em linha de três crases (`- ```x``` é código`) e em cerca de item sem fechamento seguida de linha sem recuo, casos em que o markdown não abre (ou já fechou) o bloco: a declaração real depois dela dá `não medido`. Falha fechada (nunca mede outro repositório), só registro.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta e sondas locais com repositório descartável. A prova da suíte é o CI do head (DECISÃO DO DONO 13/12 15:56), sem suíte local.
