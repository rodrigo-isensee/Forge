---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-changelog-versao-valida
commit: b5f7c29c362befc7281681df2c340e5555c0d7bb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (CHANGELOG-RELEASE-VERSAO-VALIDA, E14.22)

Revalidação por delta (E14.41) da volta 1 do PR #975 (rascunho), sobre o parecer aprovado no 410c1875 (E14.27). A segurança do código é da E14.29 (`docs/security/v048-changelog-versao-valida.md`); aqui não se refaz.

## Delta lido
`forge-check parecer delta docs/reviews/v048-changelog-versao-valida.md` → intervalo `410c18752ff16d9057c2940392ef251ccef94543..b5f7c29c362befc7281681df2c340e5555c0d7bb`, no domínio: `bin/forge-changelog`, `tests/mutantes/v047-changelog-anexar.json`, `tests/mutantes/v048-changelog-versao-valida.json`, `tests/test_changelog.py`.

## Verificação
- ci: b5f7c29c362befc7281681df2c340e5555c0d7bb verde
- Run 46179211088 do head b5f7c29c: suíte 1/5 a 5/5, bateria (passos, python 3.14, verificações longas), instalação, teto de pulados, catraca (conferência) e árvore já provada com sucesso; só `bateria (pareceres)` e o agregado `bateria` falharam, que esperam os pareceres.
- `python3 -m unittest tests.test_changelog`: 100 testes, OK.
- `bin/forge-mutante --processos 1 --ids M3,M5,M6,M7 tests/mutantes/v048-changelog-versao-valida.json`: M3 (`:178`), M5 (`:181`), M6 (`:200`) e M7 (`:272`) morreram; `--ids M3 tests/mutantes/v047-changelog-anexar.json`: M3 (`:272`) morreu, com o `de` realinhado ao `[0-9]`.
- `bin/forge-mutante --cobertura --base 410c1875`: as 4 linhas de guarda do delta (181, 200, 202, 272) cobertas; `--conferir --base 127904fe`: o trecho de cada spec do diff está no lugar.
- Tamanho (H1): 4 linhas de código mudadas em `bin/forge-changelog`, um comportamento.

## Leitura
- A1 (segurança e QA): `\d` trocado por `[0-9]` nas linhas 181, 200, 202 e 272, como pedido. Como o `fullmatch` da 200 vem antes, o `0[0-9]` da 202 só vê dígitos ASCII (trocá-lo de volta por `0\d` é mutante equivalente, sem spec, correto); o M1 só realinhou o `de`.
- Testes novos: S1 (`0.4.٠٩`) e S2 (largura total) param em "Versão no formato X.Y.Z." com nada gravado; manifesto `٠.٣.٠` recusa a release; `--anexar ٠.٢.٠` recusa no formato sem tocar CHANGELOG nem fragmento. Cada um mata o mutante que devolve o `\d` (M5 a M7): teste de comportamento do ramo de falha, não leitura da fonte.
- M3 da v047: o `de` acompanhou a linha 272 e o mutante segue morrendo.
- A2 (QA): o comentário em `test_versao_maior_com_zero_sem_zero_a_esquerda_e_aceita` diz que é guarda de falso positivo e passa na base por desenho; resolve.
- A data da linha 208 (`\d{4}-\d{2}-\d{2}`) tem a mesma classe e já é cartão (CHANGELOG-DATA-ASCII), fora do delta.
- Commit único `fix(changelog): ...`, Conventional Commits em português.

## Parecer
Aprovado no b5f7c29c: o delta corrige o A1 nas quatro linhas, com teste por guarda e mutante declarado que morre, e o A2 do QA está resolvido.
