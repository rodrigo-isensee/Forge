---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-modelo
commit: 6c04758e87038e120c249202c12fa4f2d47ab21b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.262, PR 998, 1ª rodada no head 6c04758e)

Escopo lido: `git diff 62d6f42f..6c04758e` (Base-sha do brief): `bin/forge-abrir-pr`, `tests/test_forge_abrir_pr.py`, `tests/mutantes/v048-abrir-pr-modelo.json` e `-2.json`, `changelog.d/v048-abrir-pr-modelo.md`, `docs/indice-forge.md`. Item da etapa E14.228 (O2-ABRIR-PR-UNICO, PR2).

## Verificação
- ci: 6c04758e87038e120c249202c12fa4f2d47ab21b verde
- Fonte do CI: run 46244669125 `completed success`, todos os jobs do PR verdes, inclusive suíte 1/5 a 5/5, bateria e instalação; catraca run 46244694285 verde. O run 46245788078 é do descendente b8b6be64, só `docs/security/`.
- suíte: 6c04758e87038e120c249202c12fa4f2d47ab21b rc=0 módulos=test_forge_abrir_pr
- Testes do diff, à mão: `python3 -m unittest tests.test_forge_abrir_pr` · 17 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1` nas duas specs · M1 a M14 morreram, rc=0.
- Cobertura das guardas: `bin/forge-mutante --cobertura --base 62d6f42f` · toda linha de guarda mudada coberta por um mutante, rc=0.
- Tamanho (H1): 62 linhas de código em `bin/forge-abrir-pr`, um comportamento (montar o corpo pelo modelo quando falta `--corpo`); dentro do teto.

## Leitura (checklist)
1. Escopo: faz o que a E14.228 pede, sem `--corpo` o corpo sai de `.github/pull_request_template.md` sem comentários e com as seções dadas; falta de `Projeto de origem`, `Situação observada` ou `Como medir` sai 1 com a lista, antes de qualquer conferência e sem chamar o `gh`. O corpo montado segue pelas mesmas conferências do PR1 (mutante, catraca `regras` e `pr-texto`, remoto) antes do `gh pr create --draft`.
2. Regras: rascunho continua obrigatório; `--corpo` com `--secoes`/`--secao` recusado (sai 2); fragmento em `changelog.d/`, `CHANGELOG.md` intocado; índice derivado regerado.
3. Legibilidade: `partes`, `ler_secoes` e `montar_corpo` são curtas e de propósito único.
4. Erros: arquivo de seções ou modelo ilegível sai 2 com mensagem; seção vazia ou `--secao` sem `=` conta como não dada e cai na lista do que falta (testado).
7. Testes: 6 novos de comportamento, por subprocesso com `-I` e `gh` falso; o corpo completo é comparado por igualdade no caso principal.
9. Commits: três commits coerentes (feat, test, docs) mais o merge da `develop`.

## Achados
- A1 (recomendado) bin/forge-abrir-pr:88 · Com o modelo real, o corpo montado termina com o placeholder `Rótulo: <linha DECISÃO DO DONO ...>` (reproduzido via montar_corpo). Sugestão: opção para a linha Rótulo ou tirá-la sem valor; o teste usa modelo sem essa linha.
- A2 (recomendado) bin/forge-abrir-pr:146 · O código de saída do `git diff --name-only` é ignorado: se falhar, `O que muda` sai com um item vazio (- ``) em vez de parar com 2, como as outras leituras do git. Sugestão: conferir o código e sair 2.
- A3 (recomendado) bin/forge-abrir-pr:80 · Seção dada com título fora do modelo (erro de digitação, como `Sem Teste`) é descartada em silêncio; só as três exigidas acusam a falta. Sugestão: listar as seções dadas que não existem no modelo e sair 1.

## Parecer
Aprovado. O comportamento pedido está implementado, testado pelo ramo de sucesso e pelos ramos de falha, com as 14 guardas mudadas cobertas por mutantes que morrem, e o CI do head 6c04758e está verde. Os três achados são recomendados (nenhum é defeito com gatilho no comportamento pedido; o A1 o próprio autor já apontou, e o brief o classifica como recomendado) e viram cartão depois do merge (`R-REVIEW`).
