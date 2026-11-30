---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-promover-so-parecer
commit: 323343eaca2755d1ac8a9fe11bd056b1f20ae598
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.718, PR 1052, 1ª rodada)

Gatilhos: scripts/ (controle do Forge: passo 1c do forge-fechar e promoção develop -> homolog)

Lido: o diff inteiro `d2e949a4..323343ea` (scripts/promover-homolog.py, tests/test_promover_homolog.py, tests/mutantes/v048-promover-so-parecer.json, changelog.d/), o `frontmatter()` do script (scripts/promover-homolog.py:74) e a regra que o `forge-check docs` usa para o mesmo caso (bin/forge-check:410, `PASTAS_LIVRES`).

## Achados
- A1 (bloqueante) scripts/promover-homolog.py:124 · `campos is None` passou a tirar da conta, em vez de parar, todo .md das 4 pastas: parecer com frontmatter sem fechamento, com BOM ou linha em branco no topo, e .md sem frontmatter em docs/reviews e docs/qa; a porta 1c e a promoção passam um parecer reprovado (S1 a S4)
- A2 (recomendado) tests/test_promover_homolog.py:186 · o teste perdeu o caso que barrava; reponha um .md sem frontmatter em docs/reviews (ou docs/qa) e um parecer com `---` sem fechamento em docs/security, ambos com rc 1, e um mutante que solte a pasta da exceção

## Sondas
- S1 · docs/security/x.md = "---\ntipo: revisao-seguranca\nparecer: reprovado\n" sem `---` de fechamento, promover --dry-run · espera: rc 1 (parecer malformado) · obtido: rc 0 (na d2e949a4: rc 1 "sem frontmatter")
- S2 · docs/reviews/x.md = BOM + PARECER reprovado do teste, promover --dry-run · espera: rc 1 · obtido: rc 0 (na d2e949a4: rc 1)
- S3 · docs/reviews/x.md = "\n" + PARECER reprovado do teste, promover --dry-run · espera: rc 1 · obtido: rc 0 (na d2e949a4: rc 1)
- S4 · docs/reviews/x.md = "# Review reprovado\nparecer: reprovado\n", promover --dry-run · espera: rc 1 (reviews só guarda parecer) · obtido: rc 0 (na d2e949a4: rc 1)

## Detalhe dos achados
**A1.** Evidência: scripts/promover-homolog.py:124-125; o `frontmatter()` (linha 74) devolve `None` tanto para "não começa com `---`" quanto para "abriu `---` e não fechou", e o primeiro `strip()` não tira BOM. O `forge-check docs` só trata como documento livre o .md que não começa com `---` e só em docs/devops e docs/security (bin/forge-check:410); em docs/reviews e docs/qa, sem frontmatter é violação. O script ficou mais largo que a regra que ele diz seguir (ADR 0004) e que o pedido pediu ("aceitar como parecer só o arquivo com frontmatter de parecer"). Caminho: um parecer reprovado com o frontmatter quebrado (edição à mão, merge mal resolvido, BOM do editor, ou um agente que quer passar) chega à develop ou à homolog; o passo 1c do forge-fechar e a promoção, que são a última porta de leitura do valor `parecer:`, passam com rc 0 e só imprimem "fora da conta" no stdout. Antes, falhavam fechado. As outras portas (forge-check pr, forge-check docs no delta) pegam parte desses casos, mas a promoção é a conferência da leva inteira e deve falhar fechado por conta própria. Severidade: média (controle de portão que passa a falhar aberto; exige um parecer reprovado malformado na árvore). Correção mínima: tirar da conta só quando `Path(arquivo).parent` é docs/devops ou docs/security **e** o texto não começa com `---` (a mesma regra de bin/forge-check:410); qualquer outro `None` segue como problema ("sem frontmatter" ou "frontmatter sem fechamento"). Os dois documentos que motivaram o conserto (docs/devops/ci-tempos.md e docs/devops/prepush-falha-fechada.md, os únicos das 4 pastas sem `---` no topo na head) continuam fora da conta. Esforço: P. Dono: tech-lead (autor do E14.714).

**A2 (ponto do brief).** O `test_parecer_sem_frontmatter_ou_sem_valor_para` deixou de cobrir o caso sem frontmatter. Para docs/devops e docs/security isso só tira da conta o que não é parecer (é o que o `forge-check docs` já faz). Para docs/reviews e docs/qa, e para o frontmatter aberto e não fechado em qualquer pasta, afrouxa a conferência: é o A1, e nenhum teste o barra (as sondas S1 a S4 passam na head). Correção: os dois casos com rc 1 descritos na linha do achado e um mutante que troque a condição de pasta por `True`. Esforço: P. Dono: tech-lead.

Recomendação fora de achado: o BOM no topo de um parecer de docs/devops ou docs/security também faz o `forge-check docs` o ignorar (bin/forge-check:410, `startswith("---")`); está fora deste diff e vai como "Melhoria vista" no relatório.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas rodadas com o próprio harness de tests/test_promover_homolog.py, num arquivo fora do repositório, na head e na base d2e949a4. Suíte inteira: o CI do head 323343ea não está verde nesta leitura (catraca e catraca (conferência) em fail, suíte 1/5 a 5/5 pendentes); o veredito não depende dele. Sem segredo, dependência ou workflow no diff; gitleaks, osv-scanner e zizmor não se aplicam.
