---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-clone
commit: a9f479af43a8530f4dcb32cd545a7fd699699127
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (PR 1417, PR-3b, rodada 2, E1.1674)

- ci: a9f479af43a8530f4dcb32cd545a7fd699699127 verde

## Escopo da rodada
A rodada 1 (E1.1641, head 62e8d029) parou com o CI vermelho e não gravou parecer na branch (histórico do pedido, 17:19).
Por isso o `forge-check parecer delta` não teve arquivo para ler. Os achados dela eram A1 (o `de` de M17, M40 e M42 vencido),
A2 (asserção de `tests/test_autoria_clone.py:221` presa à mensagem antiga) e A3 (corpus +11 acima do teto). O restante
ficou conforme: blocos A a D do adendo, A1 a A6 da segurança e 46 mutantes mortos à mão. Esta rodada lê só o delta
62e8d029..a9f479af: a base trazida em fdf3a791 (`git merge origin/develop`, sem conflito no código do item), os commits
286de3e2, a106b91f, 0f3af609 e a9f479af, e o corpo do PR (linha `teto:` da volta 2, E1.1671, que não mudou código).

## Delta lido
- `bin/forge-check:1540-1564`: `clone_da_area` mantém a área do Forge e aceita o `.forge/wt` com `versao` só para
  quem não é o Forge. `manifesto_do_forge` lê o manifesto no HEAD e no disco, e o ilegível conta como "não é o Forge".
  Pelos testes, isso fecha o caso S1 da rodada 1 da segurança: o clone do Forge, com o manifesto no disco ou no HEAD,
  num `.forge/wt` qualquer, não tem autoria no publicar. As sondas novas da segurança estão em `## Parecer`.
- `hooks/conformidade.py:4633-4634`: `pasta_de_controle_do_clone` segue o `e_o_forge` do `forge_pareceres`
  (manifesto sem `.forge/versao`). Isso dá a paridade pedida, com caso novo na tabela de
  `test_paridade_area_e_pasta_de_controle`. Há uma divergência que fica do lado seguro: o hook não lê o HEAD. Num clone com
  o manifesto só no HEAD, o hook grava na pasta de `<x>`, mas o publicar o tira da área e recusa. Nada que hoje recusa
  passa a passar (R-DECISAO).
- `hooks/conformidade.py:2166-2168`: `contrib()` é lido uma vez (A3). O corpus vai de 7175047 a 7175053 (+6), dentro da
  alçada de +0,5% dos hooks, com a prova em `tests/provas/v0479-corpus-custo.md`.
- Specs: o `de` de M17, M40 e M42 (v0481) e o de 3B-M20, M23, M24, M25 e M42 seguem o texto novo, o que fecha o A1
  da rodada 1 (AR-12). Os mutantes 3B-M48 a 3B-M54 são um por operando das guardas novas.
- `tests/test_autoria_clone.py:221-222`: a recusa segue a mensagem do `pr_aberto` com ancestral (PR 1412) e prova o
  mesmo motivo, sem `autoria:`. Isso fecha o A2.

## Teto (H1)
A contagem `git diff --numstat --no-renames c47babc8...a9f479af` dá 162 linhas de código: `hooks/conformidade.py` 94,
`bin/forge-check` 64 e `bin/forge-testes` 4. No head da rodada 1 eram 140; os +22 são o N8 e a leitura única do A3.
O motivo da linha `teto:` se sustenta. Reproduzi as duas sondas dele: com o `hooks/conformidade.py` da develop,
`tests.test_autoria_clone` dá 16 falhas e 10 erros em 30; com o `bin/forge-check` da develop, 12 falhas e 11 erros.
O argumento decisivo, porém, é o N8. Com o código de fdf3a791, que é o item sem o delta, o mesmo módulo dá 3 falhas,
na paridade (`z/.forge/wt/c` e `z/.forge/wt/f`) e no publicar fora da área. Tirar os 22 a mais para outro PR mesclaria
um bloqueante explorável da segurança. Um comportamento só: a escrita do registro com `raiz` e o casamento por `raiz`
no publicar. A linha do PR omite os 4 de `bin/forge-testes` na soma 94 + 64, o que não muda o veredito.

## Verificadores
- Suíte do item: `python3 -m unittest tests.test_autoria_clone`, 30 testes OK no a9f479af. A suíte inteira roda no CI
  verde do head (as 10 partes, bateria e instalação); a catraca segue à espera do rótulo do dono, como previsto.
- `bin/forge-mutante --cobertura --base c47babc8`: sem `sem mutante`; as 4 isentas casam (com `--base fdf3a791` a
  isenta `base.is_dir()` sai "velha" só porque a linha anterior a ela é a do próprio item).
- `bin/forge-mutante` oficial em `v049-e1819-3b-7.json`: recusado pelo semáforo (load1/nproc 1.00, teto 0.75).
  Matei à mão, um a um, os mutantes das guardas do delta, cada um com os testes da spec: 3B-M50 a M54, 3B-M42, M48,
  M49, 3B-M20, M23, M24 e M25, 12 de 12 mortos.
- `--conferir --base c47babc8` sai com rc 1 só por `id de mutante repetido` (M17 a M20) entre a
  `v0481-g2-1-publicar-3.json` e specs antigas da develop. Os ids não mudaram neste PR, e o `ConferirTodas` está verde
  no CI.

## Parecer
Aprovado no a9f479af no que cabe ao review. O delta fecha os A1, A2 e A3 da rodada 1, sem afrouxar recusa; as guardas
novas têm mutante e teste de comportamento do ramo de falha; a linha `teto:` se sustenta neste head.

O fechamento do N8 é da segurança (R-SEGURANCA), e ela reprovou o mesmo head (730ef1d8): A1, N11 reaberto pelo
`.forge/versao` escrito no clone; A2, N8 aberto pelo HEAD sem o manifesto; sondas S1 a S3. Cito o parecer dela sem
refazê-lo. O que escrevi acima sobre o N8 vale só para o caso que os testes cobrem, não para as sondas dela. O merge espera
a volta da segurança. Se a correção somar linhas de código, o teto volta a ser julgado no delta da volta.

O rótulo `afrouxa-regra` e a DECISÃO DO DONO da D-4 seguem pendentes para o merge (arquivos protegidos), fora deste
parecer.
