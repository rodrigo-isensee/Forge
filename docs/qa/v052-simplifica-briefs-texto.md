---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-briefs-texto
commit: 4a8a0049e012e5507648c67e7c414b5333beae0d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v052, PR 1927 (E900.603)

- ci: 4a8a0049e012e5507648c67e7c414b5333beae0d verde

Lido no `gh pr checks 1927`: concluídos e verdes, salvo os pulados (só de push na develop e a cobertura informativa) e `bateria (espera parecer)`, que aguarda este parecer.

afrouxamento real: não. Nenhum arquivo de `tests/`, `docs/regras/`, `hooks/`, `bin/`, `.githooks/` ou `.github/` no diff; as frases novas pedem mais (prova sem equivalente é `não cumprido`; correção de analisador falha fechado e vem conferida), e a explicação retirada de `skills/cyber-security/SKILL.md` não mudava a exigência da lista inteira.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Comandos e caminhos citados existem na develop | `git ls-tree origin/develop`; `bin/forge-testes --base origin/develop --listar`; `gh run view --help` | n/a | passou |
| Invariantes de `tests/config.json` intactos | arquivo fora do diff; `python3 -m unittest tests/test_forge.py` | invariantes e tetos de texto | passou (747 testes) |
| Só esclarece o lote 1a, sem mudar regra | leitura do diff por palavra contra a etapa E900.582 | n/a | passou |

## Cenários e resultado real
A execução de `tests/test_forge.py`, a listagem de módulos e a sonda do separador são de outra instância do QA, no mesmo sha, e não foram repetidas. O diff, os checks e os caminhos foram relidos para assinar.

- `tests/test_forge.py`: Ran 747 tests, OK.
- `forge-check docs --base develop`: docs: ok (antes do commit).
- `bin/forge-testes --base origin/develop --listar skills/checagem-do-brief/por-tema.md agents/ux-designer.md`: listou os módulos.
- `skills/ci-cd/SKILL.md` da develop manda ler a falha pelas anotações, como a linha nova do `brief-checklist.md` cita.
- `<pedido>` é o `pedido:` do frontmatter: confere com o `publicar` em `bin/forge-check`.
- Caminho literal no cache do `gh`: a forma do hook aceita o caminho por extenso; o papel só de leitura segue recusando a atribuição na linha, como o texto diz.
- Separador no parecer: a validação estrita recusa U+2028 em linha de achado e aceita na prosa; a orientação (nome ou código) vale nos dois casos, a justificativa é mais ampla que o código. Não bloqueia.
- O merge sobre a develop (que avançou depois da base) sai sem conflito.
- Não conferido: o que a ferramenta de escrita faz com um escape; o efeito dos textos nos autores.
- Sem teste novo nem controle: vermelho antes do verde e mutantes não se aplicam.
