---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-nome-nao-utf8
commit: 4f8133582bcb1f8cb1da6bf52e098681cc1f2a73
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 COPIA-LIMPAR-NOME-NAO-UTF8 (PR 1321, E1.971)

- ci: 4f8133582bcb1f8cb1da6bf52e098681cc1f2a73 verde

Veredito: aprovado no head 4f813358. Plano a partir da obrigação do brief (cartão F2): `limpar` e `varrer` não caem com nome não UTF-8; a cópia fica (rc 2); nada afrouxa; o nome cru não vai ao terminal.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| limpar com arquivo de nome não UTF-8 não cai e a cópia fica | NomeNaoUtf8.test_ataque_1 | byte inválido no status -z | passou (cai na base) |
| `--seco` diz o mesmo motivo, nada muda | test_ataque_2 | modo seco | passou (cai na base) |
| .pyc de nome não UTF-8 em `__pycache__` ignorado segura a cópia (falha fechada) | test_ataque_3 (detach e branch) | gerado × estranho | passou (cai na base) |
| cópia limpa sem estranho ainda é apagada (nada afrouxa) | test_ataque_4 + Limpar (54 testes) | cópia limpa | passou |
| nome com quebra de linha e byte inválido | test_ataque_6 | separador no nome | passou (cai na base) |
| varrer lista entrada não UTF-8 com repr | test_ataque_5 | nome cru fora da tela | passou (controle: passa na base) |
| varrer com cópia suja de nome não UTF-8: fica, sem UnicodeEncodeError nem nome cru | test_ataque_7 | stdout | passou (cai na base) |

## Provas
- `python3 -m unittest tests.test_forge_copia.NomeNaoUtf8 tests.test_forge_copia.Limpar` (FORGE_SUITE_PROCS=1): 54 testes, OK.
- Vermelho: `bin/forge-testes --vermelho d818a600ea6a4804e266988d2f33291012926d43 --modulos test_forge_copia` saiu 0: `vermelho: base=d818a600ea6a head=4f8133582bcb` e 5 testes de NomeNaoUtf8 provam (asserção: ataques 1, 2, 3, 6, 7), `contagem: não prova (passa na base)=146; prova (asserção)=5`.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-copia-utf8.json`: M1 morreu (bin/forge-copia:352), M2 morreu (:303), M3 morreu (:810), rc 0. `v049-copia-limpar-clone-d2.json` (âncora do M1 movida): M1 a M6 morreram, rc 0.
- Cobertura: `bin/forge-mutante --cobertura --base d818a600...`: a condição mudada (:352) está coberta por M1 de ambas as specs; as demais linhas (errors= em :300, reconfigure em :810) não são condição e têm M2 e M3.
- Conferência: o stderr do Python já escapa com backslashreplace; só o stdout precisava do reconfigure. O `gerado` só ganhou recusa (mais restrito), nada afrouxa.
