---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p5-stacks
commit: e59b6164a4dcd4fc2e654fa37ca1ea9abfcdd411
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (BP15 P5, seção Entrega nas stacks; E14.1210)

- ci: e59b6164a4dcd4fc2e654fa37ca1ea9abfcdd411 verde

Diff lido: `e0e251db..e59b6164` (1 commit), 4 arquivos: `stacks/node-react/pronto.md` (+6), `stacks/python/pronto.md` (+6), `tests/test_stacks_entrega.py` (novo, 89), `changelog.d/v048-bp15-p5-stacks.md`.

## Achados
- A1 (recomendado) tests/test_stacks_entrega.py:34 · O desenho pede "nenhum provedor hospedado citado como padrão"; o teste só barra URL e exige a frase "nunca hospedado". Um nome de serviço hospedado sem URL passa. Cartão: lista de termos de provedor hospedado na seção, como a de neutralidade.
- A2 (recomendado) tests/test_stacks_entrega.py:14 · O trecho "uso" exigido na linha `- Uso:` é fraco (qualquer palavra com "uso" serve). Exigir `evento` e os campos de `docs/devops/uso.md` (funcao, resultado, duracao, versao, dia) amarra a stack à lista de permitidos.

## Parecer
Aprovado. Faz o que a linha P5 do desenho `bp15-entrega-de-produto.md` pede, nem mais: cada `pronto.md` ganha `## Entrega` com 4 linhas (teto 5), a pasta do preview (`web/dist` coerente com a arquitetura de referência `web/` + Vite da node-react; vazia na python, com a escolha em ADR do projeto), a flag lida pela biblioteca padrão com valor padrão na falha e OpenFeature opcional só com provedor local, e o evento `uso` pelo logger da stack (pino, `logging`) com exatamente os campos permitidos de `templates/projeto/docs/devops/uso.md`, OpenTelemetry opcional com exportador local.

- R-NEUTRO e ADR 0001: nomes de linguagem e biblioteca (pino, Vite, `tomllib`, `process.env`) só em `stacks/`; o núcleo não foi tocado. As referências do núcleo citadas (`skill ci-cd`, `feature-flags.md`, `uso.md`, `PREVIEW_PASTA` no `ci.yml` do modelo) existem na base (P2, P3 e P4 já integrados).
- R-CUSTO: nenhum serviço hospedado como padrão; nenhuma URL.
- Teste: `python3 -I tests/test_stacks_entrega.py` 11 OK; percorre `stacks/` com mínimo de 2 pacotes (checklist 11); sonda manual trocando "nunca hospedado" por "hospedado" em `stacks/python/pronto.md` deixa o teste vermelho (revertido). Casos de falha cobrem seção ausente, repetida, acima do teto, URL, linha ausente, repetida e cada trecho exigido.
- Guardas: o diff não muda código de controle (só documentação de stack e teste novo); sem mutante a declarar.
- Tamanho (H1): 12 linhas de documentação e 89 de teste; dentro do teto.
- Commit: Conventional Commits em português, um commit coerente; fragmento em `changelog.d/` presente, sem editar o `CHANGELOG.md`.
- CI: `gh pr checks 1121` no head e59b6164 com todos os checks concluídos verdes; só `bateria (espera parecer)` pendente, que espera este parecer.
