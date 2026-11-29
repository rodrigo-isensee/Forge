---
tipo: qa
contrato: 1
pedido: release-0.48.1
branch: melhoria/marca-0.48.1
commit: 78bc920077189e83976029d726aa328073855636
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: release-0.48.1

- ci: 78bc920077189e83976029d726aa328073855636 verde via 0aa5d7f9ddf53063714a9ec1a4f449981f642f2d

Leva da 0.48.1 contra a main (`origin/main..0aa5d7f9`: 75 commits, 287 arquivos). Passada única, sem rodar a bateria inteira (R-QA, PARECER-LE-O-CI). O head do PR #989 (`0aa5d7f9`) é descendente do Revisar-sha `78bc9200`; o diff entre os dois é só `docs/qa/`, `docs/reviews/` e `docs/security/` (G3.7), e o CI abaixo é o do head.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Versão e CHANGELOG batem | `plugin.json` `"version": "0.48.1"` e `## [0.48.1] - 2026-11-29`; `python3 -m unittest tests.test_changelog tests.test_bancada_versao tests.test_fechar_gh_versao tests.test_forge_check_versao_livre tests.test_textos_ci_custo`: 156 testes, OK | versão ≠ changelog | passou |
| Nenhum fragmento pendente | `ls changelog.d` mostra só `README.md`; `## [Não publicado]` vazio | fragmento esquecido | passou |
| CI do head todo verde | `gh pr checks 989`: bateria, bateria (pareceres, passos, python 3.14, verificações longas), suítes 1 a 5 de 5, teto de pulados, catraca e conferência, instalação, árvore já provada: todos pass; os `skipping` são os de push na develop | check pendente ou vermelho | passou |
| Checks exigidos de homolog e main verdes no caminho | regras de branch da API do GitHub para homolog e main exigem `bateria`, `catraca` e `bateria (python 3.14)`; os três estão pass no head | check exigido ausente | passou |
| Nada custa dinheiro (R-CUSTO) | o diff da leva em `.github/` é só `catraca.yml` (`permissions: {}` no agregador, corta privilégio); sem chave nem API paga nova; o passo de npm do claude-code nos workflows já existia na main e é gratuito | custo novo | passou |

## Cenários e resultado real
- Regras afrouxadas: pelo brief, dez PRs com o rótulo `afrouxa-regra` e afrouxamento real só no #984 (decisão do dono de 14/11, Q1); referência para o PR da main, não revalidei os dez PRs (cada um tem parecer próprio no pedido v048).
- Vermelho antes do verde e mutantes por linha de guarda pertencem aos pedidos de origem, aprovados nos PRs deles; esta etapa é a marca da versão.
- Segurança, review e devops têm pareceres próprios, fora deste.
