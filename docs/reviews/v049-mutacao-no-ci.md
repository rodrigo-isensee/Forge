---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-no-ci
commit: eab99886961850cabf050745037d7545b35a0be8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2169, PR 1447, revalidação depois da volta 4, E1.1941; revisão conjunta com a segurança)

Head conferido: `gh pr view 1447 --json headRefOid` = eab99886961850cabf050745037d7545b35a0be8, sem commit depois do revisado.

- ci: eab99886961850cabf050745037d7545b35a0be8 verde
  (run 49360138885, headSha confere, conclusion success; todos em pass ou skipping por desenho, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho; a perna `mutação (specs do diff) (tests/mutantes/v046-ci-lote-e1.json)` em pass)
- contagem: 0 bloqueante, 1 recomendado
- delta lido: `forge-check parecer delta docs/reviews/v049-mutacao-no-ci.md` (revalida: sim, `tests/test_suite_partes.py` mudou); pela ordem do dono, só o intervalo e8bff49d..eab99886: `tests/test_suite_partes.py` (+13/-1); `docs/qa/` e `docs/security/` são pareceres, fora do domínio

## O que a volta fechou
- A4 da segurança (S10, S11): `partir_o_ci` (tests/test_suite_partes.py:581-586) deixa de descartar o bloco cujo id o `re.match` não lê; ele entra como `<sem id N>` e a F6 o vê. A dimensão "forma da linha do id" fica fechada por construção (falha fechado), sem enumerar mais formas. Sondas minhas no head: id com ponto e id com acento também caem em `<sem id N>` (job inválido no GitHub, F6 vermelha, como deve); `jobs:` com comentário na linha dá `ValueError` no `split` (vermelho, não verde falso).
- O ramo novo não muda o ci.yml real: `quem_roda_o_mutante` segue `["mutacao"]` (tests/test_suite_partes.py:804 e :809); o único bloco sem id no arquivo real é o vazio do começo, que o `bloco.strip()` descarta.
- Teste do ramo de falha: os subTest S10 e S11 (tests/test_suite_partes.py:827-834) provam a troca com `assertNotEqual` e exigem dois nomes, o segundo `<sem id`. Testes afetados rodados aqui: `tests.test_suite_partes.FiacaoDoCI`, 21 testes, OK.

## F6 por texto ou por `yaml.safe_load` (decisão conjunta com a segurança, ordem do dono da 4ª volta)
Decisão: a F6 segue lendo o texto, com falha fechada no que não resolve; não passa a ler a árvore por `yaml.safe_load`. Por quê:
1. Os testes do Forge são só da biblioteca padrão (`.claude/CLAUDE.md`, tabela "Estrutura": `tests/`), e o ci.yml não instala PyYAML em nenhum job (nenhum `pip install` em `.github/workflows/`). Ler por yaml é dependência nova no CI, fora do escopo deste item, e sem ela a F6 cai no import.
2. O que a F6 guarda é a string `forge-mutante` no job; o yaml não fecha a ofuscação dela (`bin/forge-mut""ante`, script intermediário), que nenhum dos dois leitores vê. O ganho do yaml fica só nas formas que o carregador resolve.
3. Dessas formas, a sintaxe da linha do id já falha fechado (esta volta), e o fluxo no nível de `jobs:` dá `ValueError`. Sobra uma, que cruza blocos: âncora e alias (S12 abaixo). Ela se fecha no texto, recusando alias em `jobs:` (o ci.yml real tem 0 âncoras e 0 aliases pelo `yaml.parse`), sem trazer o yaml.

Com a segurança: o parecer dela no head anterior (docs/security/v049-mutacao-no-ci.md:36) já levou o alias a cartão, não a bloqueante, porque não provou que o carregador do GitHub aceita a forma; sigo a mesma classificação. Provar isso custaria um run de CI só para isso (`R-CUSTO`), e a F6 é guarda de fiação (velocidade do PR), não fronteira de segurança.

Sonda S12 (local, no head): âncora `&passosmut` no `steps:` do job `mutacao` e `steps: *passosmut` num job `outro` · espera: `["mutacao", "outro"]` · obtido no texto: `["mutacao"]`; no `yaml.safe_load`: `["mutacao", "outro"]`.

## Achados
- A1 (recomendado) tests/test_suite_partes.py:574 · F6 não vê job que roda o forge-mutante por alias YAML (S12: `steps: *passosmut` fica fora de quem_roda_o_mutante); recusar no texto alias e merge `<<` dentro de `jobs:` (o ci.yml real tem 0), sem trazer PyYAML. Cartão, como o da segurança.

## Parecer
Aprovado. O delta fecha o A4 da segurança (S10, S11) por construção, com teste do ramo de falha, e o CI do head está verde. A F6 fica no texto, pelos motivos acima; o alias (S12) vira cartão depois do merge, com o dono indicado pela segurança. Os recomendados das rodadas anteriores (if invertido do ci.yml:808 e nome da perna vazia da matriz) seguem para cartão.
