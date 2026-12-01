---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p2-flags
commit: 9544fac208e85087201c60f85e36a7e1ac9c4218
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (BP15 P2, inventário de feature flags; PR 1110, E14.1120)

- ci: 9544fac208e85087201c60f85e36a7e1ac9c4218 verde

## Escopo lido
Só o diff `37048f5a...9544fac2` (6 arquivos, +83 −3), contra a linha P2 de `docs/arquitetura/bp15-entrega-de-produto.md`.

## Parecer
Aprovado.

- **Conforme o desenho P2.** `templates/projeto/docs/engineering/feature-flags.md` traz o inventário com as 7 colunas (chave, tipo, dono, padrão, criada em, remover até, cartão de remoção), os 4 tipos, padrão desligada, valor padrão devolvido na falha da leitura, origem em configuração versionada ou variável lida na partida, mecanismo a cargo da stack, sem serviço hospedado (salvo ADR do projeto), cartão de remoção e teto de 10 com troca no mesmo PR. `praticas.md` ganha uma linha "leitura" apontando para o modelo, com "vencida é achado recomendado". A skill ganha 1 linha (item 13), dentro das 6 permitidas.
- **Texto encurtado na skill `engineering-practices`: nenhum dever saiu.** (1) Sai a frase "O checklist abaixo vale para o que é de leitura.": a frase anterior, que fica, já diz que o review lê só as regras "leitura" e cita a saída das "ferramenta"; os invariantes de `tests/config.json` dessa seção ("decidida por: leitura", "cita a saída dos comandos das regras \"ferramenta\"", "vira pendência no parecer, não revisão manual") seguem presentes. (2) No item 12 sai só o parêntese de exemplos (`head_do_pr`, `ls-remote`); a regra (o falso de `git` ou `gh` confere a mesma regra do script, nome exato) e a consequência ficam inteiras. Nenhum teste nem invariante procura os trechos removidos (grep em `tests/` e `tests/config.json`). A skill fica com 73 linhas (limite 133) e 7153 caracteres (antes 7159).
- **`bin/forge-testes`.** O `test_modelo_flags` entra em `CONTEUDO`, o mesmo conjunto dos leitores de texto de `skills/` e `templates/`; o mapa `(agents|skills|docs)/.*` e `(migrations|templates)/.*` já o alcança por esse conjunto. Só uma tupla de nomes muda: nenhuma guarda nova, sem mutante a declarar.
- **Teste.** `tests/test_modelo_flags.py` confere as 7 colunas na ordem, as regras centrais, a linha única de `praticas.md` terminada em `leitura`, o apontamento e o limite da skill, e a ausência de 12 nomes de biblioteca ou serviço de flag no núcleo (ADR 0001, `R-NEUTRO`). Rodei: `python3 -I -m unittest discover -s tests -p test_modelo_flags.py` → `Ran 5 tests ... OK`.
- **Suíte e CI.** Não rerrodei a suíte: `gh pr checks 1110` no head `9544fac2` está todo verde, fora `bateria` e `catraca`, que esperam o parecer.
- **Commit e changelog.** Um commit em Conventional Commits em português; o fragmento `changelog.d/v048-bp15-p2-flags.md` está presente e o `CHANGELOG.md` não foi tocado.
