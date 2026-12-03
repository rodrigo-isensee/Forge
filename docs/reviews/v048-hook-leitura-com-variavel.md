---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-hook-leitura-com-variavel
commit: 75ce958543c510acc39fcd5246ec2df4a037e86a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, HOOK-LEITURA-COM-VARIAVEL (E14.1371), junção com a develop no PR 1142, etapa E14.1464

## Parecer
Aprovado no head 75ce9585: é o merge de 92cdd841 com a develop em 2647062b. Só revisei o delta (H3, R-REVIEW). Lido com `forge-check parecer delta docs/reviews/v048-hook-leitura-com-variavel.md`, intervalo 63845d00..75ce9585, sem o que veio da base. No domínio: `hooks/conformidade.py`, `tests/apoio_volta_unica.py`, `tests/mutantes/v048-hook-leitura-com-variavel.json` e `tests/provas/v0479-corpus-custo.md`.

- ci: 75ce958543c510acc39fcd5246ec2df4a037e86a verde

`gh pr checks 1142` sai com rc=0. O run 46964410967 tem `headSha` 75ce9585 e `conclusion` success. As 10 partes da suíte, a instalação, os passos, as verificações longas e o teto de pulados passaram.

Junção (`git show --remerge-diff 75ce9585`): o conflito ficou só em dois arquivos, os dois de medida, sem código.
- `tests/apoio_volta_unica.py`: os dois comentários foram mantidos (GRUPO-B-MOVIMENTO-PROXIMO e HOOK-LEITURA-COM-VARIAVEL). `interpretador` vale 6722984 = 6720593 + 2391, que confere. A frase 6720593 -> 6722984 também confere. Os outros campos de `MEDIDA_DO_CORPUS` não mudaram.
- `tests/provas/v0479-corpus-custo.md`: as duas seções estão inteiras. A seção da develop vem antes e a desta branch depois. A linha nova da junção soma 649561 + 553 + 2391 = 652505, e 652505 / 5897219 dá 11,065%, ou seja, 11,06%, que confere. 2391 / 6720593 dá 0,0356%, ou seja, +0,036%, que confere.
- `hooks/`: `git diff 92cdd841 75ce9585 -- hooks/` vem vazio. O merge não mexeu no hook.

O que o delta da ferramenta traz antes da junção é o commit cf117a1d (E14.1458). Ele vem depois do meu parecer da volta 1 e eu o li:
- `hooks/conformidade.py:1136`: `palavras[1:2] == ["gh"]` passou a `"gh" in palavras[1:2]`. As duas formas são equivalentes, porque a fatia tem no máximo um item. O motivo está no comentário da linha: o teste de timeout de rede lia a lista literal como subprocesso.
- O `de` do N10 na spec acompanha a linha nova. O `para` não mudou.
- `bin/forge-mutante --base 63845d00 --processos 1 --ids N10 tests/mutantes/v048-hook-leitura-com-variavel.json`: `N10 · morreu · hooks/conformidade.py:1136`.

Essa troca é de uma linha, não muda o comportamento e cabe no teto H1. As mensagens dos commits seguem Conventional Commits e citam a etapa. A suíte não foi rodada por mim: vale o CI do head (G3).
