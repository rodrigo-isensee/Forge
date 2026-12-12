---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-h10-partes-em-comum
commit: eee76c80c52c5421fb3c2e385d308ffa3f503769
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 (E1.1545, PR 1401, partes_com_arquivo_em_comum do H10)

Etapa E1.1550, revalidação da volta 1 (brief 848, A1 do QA e da segurança). Delta lido (`forge-check parecer delta`, 6f6badf7..eee76c80, `revalida: sim`): `bin/forge_tamanho.py` (`chave_do_item` nova: NFC, `normpath`, absoluto e `..` recusam; `itens_da_linha` sem o `removeprefix("./")`), `tests/test_forge_tamanho.py` (absoluto, `..`, `//`, `./` no meio, NFD), `tests/mutantes/v049-h10-partes-em-comum.json` (M1, M3, M6 a M8 refeitos) e `-2.json` novo (M9 a M12). Fora do delta, nada relido.

## Verificações
- tamanho: código do delta cerca de 20 linhas, um comportamento (a chave de comparação do item), dentro do H1.
- cobertura: `bin/forge-mutante --cobertura --base 6f6badf7` no eee76c80 dá `coberta` nas quatro guardas do diff (bin/forge_tamanho.py:215 M7 e M8, :217 M3 e M6, :233 M11, :234 M12); M9 e M10 cobrem as duas normalizações.
- mutantes M1 a M12: `bin/forge-mutante ... --processos 1` recusou por carga (`semáforo da máquina saiu 3`, load1/nproc 1.00 no teto 0.75; nada executado). Matei à mão numa cópia descartável do eee76c80: cada `de` trocado por `para` (trecho único no arquivo), só os `testes` declarados, ambiente limpo (`python3 -E -s -m unittest`, `PATH` só): os 12 morrem, 11 por asserção e o M12 por `TypeError` (o `None` no conjunto quebra o `sorted`; morto, mas não por asserção). `PartesEmComum` sem mutante: `Ran 11 tests ... OK`.
- sondas de leitura na `chave_do_item`: `a/b/../c` e `//bin/p1.py` recusam; `bin/p1.py.` compara igual a `bin/p1.py`; `.` e `bin/.` passam como `.` e `bin` (ver A1).
- ci: eee76c80c52c5421fb3c2e385d308ffa3f503769 verde
- ci lido: `gh pr checks 1401`, run 48871450973 `completed success`, headSha eee76c80: suíte 1/10 a 10/10, instalação, verificações longas, passos, árvore já provada e `catraca (conferência)` verdes. O run do 753e278a (pareceres do QA e da segurança, diff só em docs/qa/ e docs/security/) segue em curso.
- suíte inteira não rerrodada (G3).
- revalidação E1.1550 (2026-12-12): `forge-check parecer delta` eee76c80..ad637644 dá `delta: nenhum arquivo do domínio mudou` e `revalida: não` (só docs/qa/, docs/reviews/, docs/security/); CI do head ad637644 verde (run 48873238936, `completed success`). Revalidado no Revisar-sha eee76c80, head ad637644; este commit só corrige a forma da linha `- ci:` (PARECER-LE-O-CI).

## Achados
- A1 (recomendado) bin/forge_tamanho.py:217 · `.` e `bin/.` escapam da recusa de pasta: o `endswith("/")` roda antes do `normpath`, que os vira `.` e `bin`; `./` recusa e `.` não. Mesma classe da pasta sem barra que o PR-3 recusa com a árvore (A2 da segurança); cartão: testar `/` também depois do normpath.

## Sondas

## Parecer
Aprovado. O A1 do QA e da segurança fecha: o item sai em NFC e `normpath` antes de comparar, absoluto e `..` recusam sem comparar, e cada operando das guardas novas tem mutante morto pelo teste do ramo de falha. O A1 deste parecer é recomendado: `.` e `bin/.` são pasta escrita de outro jeito, da mesma classe que já fica com o chamador que tem a árvore; vira cartão depois do merge. Merge na develop pela fila (`R-FLUXO`).
