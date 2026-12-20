---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-flags-permissao-no-servidor
commit: fb8a608b378e96fb919dee041e33adb721233889
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (flag de permissão avaliada no servidor, PR 1628)

Etapa E1.3132; revisa o item E1.3127 (cartão I-132, achado A1 da segurança no PR 1110). Diff contra a base 034ce1de4: 3 arquivos, 6 linhas somadas e 1 removida.

## Parecer
Aprovado.

- Escopo (checklist 1): a linha do tipo `permissão` em `templates/projeto/docs/engineering/feature-flags.md:17` passa a dizer que a flag é avaliada no servidor e não substitui a autorização, conferida em toda requisição. Faz o que o cartão pede, sem mais.
- Teste (checklist 7): `tests/test_modelo_flags.py:33` prende as duas ideias na própria linha do tipo, com âncora `(?m)^- \`permissão\``; o padrão não casa no modelo da base (sonda local: `casa na base: False`) e o arquivo passa no head (`python3 -m unittest discover -s tests -p test_modelo_flags.py`: 6 testes, OK).
- Guardas: nenhuma linha de guarda de código mudou (só modelo em Markdown e teste); mutante declarado não se aplica.
- Fragmento `changelog.d/v049-flags-permissao-no-servidor.md` presente, tipo `Corrigido`; `CHANGELOG.md` e `plugin.json` intocados.
- Neutralidade (`R-NEUTRO`): texto genérico, sem nome de projeto nem stack.
- Afrouxamento: não há afrouxamento real. O diff só acrescenta exigência ao modelo e um teste; `tests/config.json`, invariantes e regras com ID não foram tocados.
- Tamanho (H1): 1 linha de modelo, dentro do teto.
- Commit único em Conventional Commits, em português (checklist 9).

CI do head lido com `gh pr checks 1628` (run 50672067901, headSha fb8a608b3): todos os checks concluídos e verdes, fora `bateria (espera parecer)`, que espera este parecer.

- ci: fb8a608b378e96fb919dee041e33adb721233889 verde
