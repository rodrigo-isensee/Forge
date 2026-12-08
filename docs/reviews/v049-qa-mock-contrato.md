---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-qa-mock-contrato
commit: 6e4c74c70f1bc53262fb8c911e0c3ee7b7e6841b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (PR 1316, cartão I1, E1.946)

Diff lido: `git diff 436483d2..6e4c74c7` (4 arquivos: `skills/qa-testing/SKILL.md`, `bin/forge-testes`, `tests/test_qa_mock_contrato.py`, `changelog.d/v049-qa-mock-contrato.md`).

## Verificações
- ci: 6e4c74c70f1bc53262fb8c911e0c3ee7b7e6841b verde

- CI: run 47958570253 com `headSha` igual ao `commit:`; `gh pr checks 1316` todo `pass` (suíte 10/10, instalação, catraca, teto de pulados, bateria passos/verificações longas); só `bateria (espera parecer)` pendente, que espera este parecer.
- Critério não afrouxa: a frase anterior segue palavra por palavra, só quebrada em duas linhas do mesmo parágrafo (quebra mole do Markdown, mesmo sentido); a exigência nova soma uma condição ao pronto, sem tirar nenhuma.
- Mapa do `bin/forge-testes`: o `planejar` para no primeiro casamento (`break`); comparei a regra que casa `skills/qa-testing/SKILL.md` na base e no head carregando os dois mapas: perdidos `set()`, ganhos `{test_qa_mock_contrato}`; outro arquivo da pasta (`skills/qa-testing/outro.md`) segue na regra de grupo, igual à base.
- Nenhum teste, script ou regra lia a frase antiga em linha única (busca em `tests/`, `bin/`, `scripts/`, `templates/`, `docs/regras/` vazia).
- Sem guarda nova (só texto e uma tupla do mapa); sem mutante declarado, como o brief diz.
- Testes que o delta toca, um por vez, `FORGE_SUITE_PROCS=1`: `tests.test_qa_mock_contrato` OK, `tests.test_comando_pronto` OK, `tests.test_metricas_texto` OK.
- Neutralidade (`R-NEUTRO`): o critério não nomeia ferramenta de mock; o teste guarda isso.
- Commits: dois, Conventional Commits em português, vermelho antes do verde; fragmento em `changelog.d/`.

## Parecer
Aprovado no head 6e4c74c7. Faz o que o cartão I1 pede, sem afrouxar o critério anterior, e a regra nova do mapa é superconjunto da regra de grupo para o arquivo da skill.
