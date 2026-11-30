---
tipo: qa
contrato: 1
pedido: release-0.48.4
branch: melhoria/marca-0.48.4
commit: 4ba27e65bf5398069e46a346a48df7cb4ac61a00
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: release-0.48.4

- ci: 4ba27e65bf5398069e46a346a48df7cb4ac61a00 verde

Marca da 0.48.4 (PR 1062) e leva inteira contra a main (`origin/main..4ba27e65`: 276 arquivos; a main está na 0.48.2, a leva traz a 0.48.3 e a 0.48.4). Passada única, sem rerrodar a bateria (R-QA, PARECER-LE-O-CI); cópia própria com `+refs/pull/*/head:refs/remotes/origin/pr/*`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão sobe | `plugin.json` 0.48.4 (main: 0.48.2); seções `## [0.48.4] - 2026-11-30` e `## [0.48.3]` no CHANGELOG | versão igual à da main | passou |
| Versão e CHANGELOG batem | `python3 -m unittest tests.test_changelog tests.test_bancada_versao tests.test_forge_check_versao_livre`: 142 testes, OK | versão diferente do changelog | passou |
| Nenhum fragmento pendente | `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes"; `changelog.d` só com README.md | fragmento esquecido | passou |
| CI do head verde | `gh pr checks 1062`: bateria (pareceres, passos, espera parecer, python 3.14, verificações longas), suítes 1 a 5 de 5, catraca e conferência, instalação, teto de pulados, árvore já provada: todos pass; os `skipping` são os de push na develop; nenhum pending ou fail | check pendente ou vermelho | passou |
| PR 1050 entrou sem parecer de QA gravado | diff do merge `ca31147` (bin/forge-testes, tests/test_testes_tocados.py) conferido; `bin/forge-mutante tests/mutantes/v048-vermelho-erro-na-base.json`: M1, M2 e M3 morreram, nenhum sobrevivente; suíte no CI verde | erro de carga continua sem veredito; id igual nas duas cópias | passou |
| Custo (R-CUSTO) | o diff toca `.github/workflows/ci.yml` e `espera.yml` (novo, 87 linhas); nada de serviço pago visível, a leitura de custo é do devops (E2.3) | custo novo | passou, com remessa ao devops |

## Cenários e resultado real
- Vermelho antes do verde e mutantes dos demais PRs da leva pertencem aos pedidos de origem; só reexecutei o do #1050, que não tinha QA.
- A tabela das regras afrouxadas é do review (E2.1) e vai ao PR da main.
- Segurança, review e devops têm pareceres próprios.

## Achados
- A1 (recomendado) docs/qa/release-0-48-4.md:24 · o PR 1050 entrou na develop sem parecer de QA gravado; este parecer cobre o controle por mutação, mas o arquivo próprio do pedido v048-vermelho-erro-na-base segue ausente. Vira cartão depois do merge.
