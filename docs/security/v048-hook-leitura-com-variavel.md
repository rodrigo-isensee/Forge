---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-hook-leitura-com-variavel
commit: 75ce958543c510acc39fcd5246ec2df4a037e86a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048, HOOK-LEITURA-COM-VARIAVEL, volta 2 (E14.1466)

Revalidação só do delta. A rodada anterior (head 63845d00) fica no git. Delta lido por `forge-check parecer delta` (63845d00..12a487ac, sem o que veio da develop). No domínio, só `hooks/conformidade.py`, com uma linha alterada (cf117a1d). Fora do domínio: `tests/apoio_volta_unica.py`, `tests/mutantes/v048-hook-leitura-com-variavel.json` e `tests/provas/v0479-corpus-custo.md`.

ci: `gh pr checks 1142` no head 12a487ac (run 46968621163, `success`; de 75ce9585 para 12a487ac só muda `docs/reviews/`): bateria, catraca, instalação, suíte 1/10 a 10/10, teto de pulados e árvore já provada em `pass`; os `skipping` são os jobs de push na develop e a cobertura informativa.

## Gatilhos
Gatilhos: controle protegido (hook `conformidade`, R-CONFORMIDADE), afrouxa recusa (título com [afrouxa-regra], rótulo do dono).

## Achados

## Sondas

## Detalhe dos achados
Achados anteriores: A1 e A2 continuam corrigidos. Nenhuma das linhas deles mudou neste delta.

Delta: em `hooks/conformidade.py:1136`, a condição `palavras[1:2] == ["gh"]` virou `"gh" in palavras[1:2]`. As duas formas dão o mesmo resultado: a fatia tem no máximo um elemento, e o `in` sobre uma lista compara a string inteira, não procura substring. Conferi a função com `[A, gh]`, `[A, gh, b]`, `[A, ghx]`, `[A, xgh]`, `[A]` e `[]`, e os resultados batem com a forma antiga. A liberação não fica mais larga.

Junção 75ce9585: `git diff 2647062b 75ce9585` lista só os arquivos da própria branch, e `git diff 92cdd841 75ce9585` não traz nada em `hooks/`. A junção não resolveu conflito em arquivo do domínio. Os arquivos de `bin/`, `scripts/`, `.githooks/` e `.github/` que entraram vieram da develop e foram revisados nos PRs de origem.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática: leitura do diff e conferência da função. Não rodei a suíte local (o brief manda ler o CI) nem usei ferramenta externa.
