---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-adr-squash-restantes
commit: 2e966c196b4da62eafacef53b0d8947ef143fe6e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 ADR-SQUASH-RESTANTES (E14.459)

- ci: 2e966c196b4da62eafacef53b0d8947ef143fe6e verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nota datada de 29/11 nas ADRs 0008 e 0019 e em governanca.md e melhoria-continua.md, com a decisão do dono e `R-FLUXO` pelo ID | `NotaSquashNaDevelop.test_cada_doc_traz_a_nota_datada_de_29_11` (4 subtestes) | exatamente 1 nota por arquivo (0 ou 2 reprova); trechos "DECISÃO DO DONO de 2026-11-29 09:05", `R-FLUXO`, "merge commit", "squash" | passou no head, falhou na base |
| História não reescrita | leitura do diff contra o Base-sha: só linhas somadas nas 2 ADRs; nos 2 docs a frase existente fica e a nota é anexada | n/a | passou |
| Nota confere com a ADR 0012 | leitura: a nota de 29/11 da ADR 0012 traz a decisão das 09:05 (linha 39); a ADR 0008 aponta o item 2 e o S-16, que de fato dizem "só squash" e "squash (a develop, ADR 0012)" | n/a | passou |

## Cenários e resultado real
- Vermelho na base (à mão: export do Base-sha com o tests/test_forge.py do head): `python3 -m unittest tests.test_forge.NotaSquashNaDevelop` sai `FAILED (failures=4)`, `AssertionError: 0 != 1 : docs/melhoria-continua.md` e os outros 3 arquivos. No head: `Ran 1 test ... OK`.
- `bin/forge-testes --vermelho <Base-sha> --modulos test_forge` não terminou: ficou na fila do `R-TETO` (módulo inteiro, outra sessão pesada). A prova à mão o substitui; o CI do head cobre a suíte.
- RegrasComId e Neutralidade: verdes no CI do head (bateria, suíte partes 1 a 5, catraca).
- Mutação, E2E e acessibilidade: não se aplicam (só texto de docs e um teste de presença; nenhuma guarda de código alterada).
