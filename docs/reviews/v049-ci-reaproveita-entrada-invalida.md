---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ci-reaproveita-entrada-invalida
commit: a43ad85e4c3a9576966b9caa9d919067a706e673
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (PR 1545, filtros do ci-reaproveita na entrada inválida, E1.2442)

Base `ffbf93399f94`, diff de 1 commit (a43ad85e): `tests/test_suite_partes.py` (+26), `tests/mutantes/v049-ci-reaproveita-entrada-invalida.json` (3 mutantes) e o fragmento `changelog.d/v049-ci-reaproveita-entrada-invalida.md`. Nenhuma linha de `scripts/ci-reaproveita.py` muda: o item é só o teste e os mutantes das guardas que já existiam.

## O que foi lido
- `scripts/ci-reaproveita.py:29-35`: `main` lê o JSON no stdin, despacha `run`, `base` ou `verdes` por dicionário e, em qualquer exceção, imprime a linha vazia e sai 0; o passo `arvore` do `.github/workflows/ci.yml:293-296` lê o vazio como "não reaproveita".
- `tests/test_suite_partes.py`, classe `ReaproveitaEntradaInvalida`: roda o script de verdade em subprocesso com `-I` e ambiente limpo (só `PATH`), com `timeout`. Cobre os 3 filtros com stdin vazio, texto que não é JSON e lista no lugar de objeto (cada um cai num ramo diferente: `JSONDecodeError` nos dois primeiros, `AttributeError` no `.get` da lista) e os argumentos ausentes ou desconhecidos (`IndexError` no `argv[1]` e no `argv[0]`, `KeyError` no filtro que não existe). Afirma a tupla `(rc, stdout, stderr)` inteira, então o traceback no stderr também reprova.
- O teste de controle (`verdes` com um job válido imprime `1`) impede que o vazio venha de um filtro que nunca imprime: o teste é de comportamento, não de texto da fonte.
- A spec de mutantes: um mutante por guarda (o `except` estreitado, o `print` do vazio trocado por um valor, o `return 0` trocado por 1), cada `de` único no arquivo e na linha 33, 34 e 35, todos apontando o teste novo.

## Tamanho (H1)
0 linhas de código; teste, spec e changelog. Um comportamento só.

## Checagens por ferramenta (citadas, sem refazer)
- CI do `commit:` (run 49688290462, headSha conferido): todos os jobs `success` ou `skipped` (só os de push na develop e a cobertura informativa pulam), `instalação (python 3.14)` e `mutação (specs do diff)` inclusas; no log da mutação, as 3 guardas de `scripts/ci-reaproveita.py:33`, `:34` e `:35` com "morreu".
- Rodado aqui: `python3 -m unittest tests.test_suite_partes.ReaproveitaEntradaInvalida`, 2 testes, OK. O `bin/forge-mutante` local recusou por carga da máquina (load1/nproc 1,00 no teto 0,75, nada executado); vale a mutação do CI acima.
- Os commits depois do `commit:` no head (c0f22b64 e c5b95d5b) são só os pareceres de segurança e de QA, em `docs/security/` e `docs/qa/`.

## Parecer
Aprovado. Faz o que o cartão pede: os filtros `run`, `base` e `verdes` imprimem vazio com rc 0 na entrada inválida, com teste de comportamento de cada ramo de falha e um mutante declarado por guarda, todos mortos no CI. Commit único em Conventional Commits, com o pedido e a etapa na mensagem. Sem achados.

- ci: a43ad85e4c3a9576966b9caa9d919067a706e673 verde
gh run view 49688290462: 20 jobs success, os demais skipped (push na develop e cobertura informativa).
