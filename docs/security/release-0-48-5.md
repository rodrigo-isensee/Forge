---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.5
branch: melhoria/v048-marca-0485
commit: 8a78d8d0d45f690b95bffa6de72e0b8d7f65eb31
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: release-0.48.5, revalidação pelo delta (E2.12)

Volta por delta do parecer aprovado em 0b152119 (a 1.ª rodada, E2.4, está no git). Delta lido: 0b1521197f3a..8a78d8d0, que é o merge da develop b63e160b com #1087, #1088, #1089 e #1090 (cada um com parecer próprio aprovado em `docs/security/`) e o commit 8a78d8d0, que anexa à seção 0.48.5 do `CHANGELOG.md` os quatro fragmentos deles.

- ci: 8a78d8d0d45f690b95bffa6de72e0b8d7f65eb31 verde

## Gatilhos
Gatilhos: no delta, nenhum (texto de agentes e skills, invariantes acrescentados, fixtures e testes novos, CHANGELOG); na leva contra a main, os mesmos da 1.ª rodada.

## O que foi conferido
- `forge-check parecer delta docs/security/release-0-48-5.md`: "delta: nenhum arquivo do domínio mudou", "revalida: não". Mesmo assim, li o diff inteiro, que soma 30 arquivos: `agents/qa-engineer.md`, `agents/tech-lead.md`, `skills/briefs-e-conferencia/SKILL.md`, `skills/fluxo-do-pedido/SKILL.md`, `tests/config.json`, duas fixtures novas de bloqueio do papel `security-engineer`, o mutante M5 de `tests/mutantes/checagem-do-brief.json` (o `de` acompanha a redação nova, e o mutante ainda apaga a instrução), `tests/test_forge_mutante.py:870` (localiza o passo 5 pelo número), uma classe nova em `tests/test_jarvis_nucleo.py`, pareceres e o CHANGELOG. Nada em `hooks/`, `bin/`, `scripts/`, `.githooks/` nem `.github/`.
- Regras afrouxadas: nenhum dos quatro PRs tem rótulo (`gh pr view`, sem `afrouxa-regra`). Em `tests/config.json`, comparei todas as chaves e valores, já achatados: contra 0b152119, nenhum sumiu e entram 8; contra origin/main, nenhum sumiu e entram 12. As 4 linhas com `-` no diff são só a vírgula que passa para a linha nova. O lugar da regra: `docs/regras/R-CONFORMIDADE.md` e ADR 0008 (`docs/adr/0008-governanca-de-contribuicoes.md`).
- Catraca por PR (`tests/catraca.py --modo regras`, base = 1.º pai do merge, sem rótulo, eventos simulados): rc 0 e nenhuma saída em 24df676c (#1087), b9151f7e (#1088), 139e8663 (#1089) e e5a9d87f (#1090).
- Catraca da main (`--base origin/main --head 8a78d8d0`, eventos por `--eventos`, `--ultimo-push` e `--execucoes`, sem API): sem o rótulo, rc 1, com as mesmas 6 violações da 1.ª rodada e nenhuma nova. São elas: o teste apagado `tests/test_conferencia_base_dono.py::VoltaComABaseDoDono.test_base_do_dono_no_base_sha_passa_como_no_entrega`, mais `.github/workflows/ci.yml`, `bin/forge-check`, `hooks/conformidade.py`, `scripts/arvore-testada.py` e `tests/catraca.py`. Com o rótulo `afrouxa-regra` do dono de `tests/config.json` aplicado depois do último envio, rc 0 e as 6 liberadas. Os 5 avisos de valor esperado trocado são os mesmos e não barram.
- CI do Revisar-sha: o run CI 46594907465 (`pull_request`, headSha 8a78d8d0) deu `success` em todos os jobs: suíte 1/5 a 5/5, baterias, instalação, teto de pulados e espera parecer. O run Catraca 46596562148 também deu `success`. Os commits depois de 8a78d8d0 (5a101788, f20aa430, 756c1616) só mudam pareceres de devops, QA e review.

## Detalhe dos achados
Sem achado novo. As três recomendações da 0.48.4 continuam no estado em que estavam: abertas, fora do delta (G1.2) e não exploráveis aqui, porque os arquivos delas não mudam. São `tests/catraca.py:48`, `scripts/promover-homolog.py:127` e `templates/projeto/docs/engineering/identidade-agentes.md:5`, e seguem como cartão do tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O PR da main continua precisando do rótulo `afrouxa-regra` do dono, aplicado depois do último envio (`docs/regras/R-CONFORMIDADE.md`; ADR 0008). Ferramentas usadas: git, `gh`, `tests/catraca.py`, `forge-check parecer delta` e uma comparação do `tests/config.json` em Python. Seguem fora do PATH, como lacuna já registrada: o varredor de segredos dedicado, o auditor de dependências, o SAST, os analisadores de workflow e o varredor de imagens.
