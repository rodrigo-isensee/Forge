---
tipo: qa
contrato: 1
pedido: release-0.48.1
branch: melhoria/marca-0.48.1
commit: aa35164c7daa9e182070876acd3a98c82c07a31b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: release-0.48.1

- ci: aa35164c7daa9e182070876acd3a98c82c07a31b verde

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

## Revalidação no head d430ed4d (E2.6)
Delta desde 78bc9200: o PR 987 (bin/forge-abrir-pr, v048 E14.159) mesclado na develop e anexado à seção [0.48.1] do CHANGELOG.md (d430ed4d). O 987 está MERGED, sem rótulo afrouxa-regra (só adiciona comando; nenhuma regra afrouxada) e tem parecer próprio de qa, review e security (docs/*/v048-abrir-pr.md), fora desta revalidação.
- Versão e changelog: plugin.json 0.48.1 e seção "## [0.48.1] - 2026-11-29"; unittest de tests.test_changelog, tests.test_bancada_versao e tests.test_forge_abrir_pr: 138 testes, OK.
- Fragmentos: changelog.d só com README.md; [Não publicado] vazio.
- Contagem: a seção [0.48.1] tem 32 entradas (31 antes do 987, 32 depois); o brief diz 31. Divergência de contagem do brief, sem efeito no código nem no changelog.
- CI do head d430ed4d (gh pr checks melhoria/marca-0.48.1): todos pass (bateria, bateria python 3.14, pareceres, passos, verificações longas, suítes 1 a 5 de 5, teto de pulados, catraca e conferência, instalação); os skipping são os de push na develop. Não rerrodei a suíte.

## Revalidação no head aa35164c (E2.8, PR 994: anexo dos PRs 972, 993, 991, 990 e 978)
`forge-check parecer delta` não resolve: o commit do parecer anterior (d430ed4d) não existe mais na cópia; o delta foi lido à mão em `origin/develop...HEAD` (6 arquivos: CHANGELOG.md e 5 fragmentos apagados). O CI é o do head aa35164c.
- Cinco entradas: o diff do CHANGELOG.md bate, texto idêntico, com os cinco fragmentos apagados; Adicionado (993, 991), Alterado (972), Corrigido (990, 978), todas na seção [0.48.1].
- Fragmentos: `bin/forge-changelog conferir-release` dá "ok: changelog.d/ sem fragmentos pendentes"; changelog.d só com README.md.
- Fechado: [Não publicado] sem entrada nova; plugin.json fora do diff, segue 0.48.1.
- Regras afrouxadas na descrição do PR 994: 972 (decisão do dono 28/11, B), 990 (R-CONFORMIDADE), 978 (rótulo afrouxa-regra); vão para a descrição do PR da main.
- CI do head (gh pr checks 994): bateria, bateria (pareceres, passos, python 3.14, verificações longas), suítes 1 a 5 de 5, teto de pulados, catraca e conferência, instalação, árvore já provada: todos pass.
- Só texto de changelog: sem código, sem mutante a declarar, sem teste novo. O job "release exige versão nova e changelog fechado" não está na lista de checks do PR (roda na develop); a prova local é o conferir-release acima.
