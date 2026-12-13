---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-merge-esperar-pareceres
commit: f6de9eed56f5be3ee2c1714f79f75fd85b3c1757
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049-merge-esperar-pareceres (E1.1919, PR 1446), revalidação do delta 0deee7c3..f6de9eed

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 0. Veredito: aprovado. O A1 (bloqueante) do parecer anterior está corrigido: a espera aceita `docs/<pasta>/<branch sem o prefixo>.md` além de `<pedido>.md`; A3 (mutantes do nome derivado e teste do a1_i pelo nome da branch) também atendido; A2 (recomendado) segue como cartão, sem mudança.

`gh pr view 1446`: o head subiu para `ac504a71`; depois de `f6de9eed` só dois commits de parecer (`git diff --stat f6de9eed..ac504a71`: `docs/reviews/…md` e `docs/security/…md`). Nenhum código novo.

## Delta lido (`git diff 0deee7c3..f6de9eed`)
`bin/forge-fechar` (`avancar_so_de_parecer`: `nome_ref="${ref#*/}"`, nome com barra cai no `$pedido`, novo ramo do `case` para o nome da branch nas 4 pastas, mesmos `[AM]:100644`), `tests/test_fechar_esperar_pareceres.py` (forge-check falso acha o parecer pelo `pedido:` do frontmatter como o real; a1_i, a1_v e apagado por subTest `x` e `p1`; casos S2 "desfeito depois", S3 modo 120000, S4 renome; teste novo da branch com barra) e `tests/mutantes/v049-merge-esperar-pareceres-5.json` (E32 a E36). Linha de guarda mudada contra mutante: o ramo novo do `case` (E32 a E35) e o `|| nome_ref="$pedido"` (E36); nenhuma sem mutante.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 (i) parecer pelo nome real (`x.md`) e pelo do pedido avançam e juntam | test_a1_i_pareceres_em_commits_avancam_e_juntam_no_head_novo (subTest x, p1) | nome da branch vs `<pedido>` | passou; vermelho na base; morto por E32 |
| A1 (ii) código no commit para, inclusive "desfeito depois" (S2) | test_a1_ii_commit_de_codigo_na_espera_para | regra por commit, não por diff líquido | passou; guarda (passa na base) |
| A1 (v) outro nome (`y.md`), executável, modo 120000 (S3), renome entre pastas (S4), aceites/ | test_a1_v_parecer_fora_do_pedido_ou_em_subpasta_para | nome, modo, pasta | passou; guarda (passa na base, que é mais restritiva); mortos por E33, E34 |
| A1 (v) parecer apagado, pelo nome da branch e pelo do pedido | test_a1_v_parecer_apagado_para | status D | passou; vermelho na base; morto por E35 |
| A1 (v) branch com barra não abre subpasta (docs/security/aceites/p1.md) | test_a1_v_branch_com_barra_no_nome_nao_abre_subpasta | nome com `/` | passou; guarda (passa na base); morto por E36 |
| Demais A1 a A5 (ff, só remota, suja, apagada, prazo, rótulo, base, sem --admin, opções incompatíveis) | os 20 testes do módulo | iguais ao parecer anterior | passaram (20 de 20) |

## Vermelho antes do verde
`PYTHONDONTWRITEBYTECODE=1 bin/forge-testes --vermelho 0deee7c3 --modulos tests.test_fechar_esperar_pareceres`:
`vermelho: base=0deee7c382f1 head=f6de9eed56f5 módulos=test_fechar_esperar_pareceres (restrito por --modulos)`
`revertidos à base: bin/forge-fechar, docs/qa/…, docs/reviews/…, docs/security/…` · `mantidos no HEAD: tests/mutantes/…-5.json, tests/test_fechar_esperar_pareceres.py`
`contagem: não prova (passa na base)=9; prova (asserção)=11` (todos H=ok). Provam pela asserção, entre outros, a1_i (nome `x`) e a1_v_parecer_apagado (`x.md`). Os que passam na base são os de "para": a base só aceita `<pedido>.md`, mais restritiva, então são guarda contra afrouxar demais o ramo novo; quem prova que o ramo novo não afrouxa é a mutação abaixo.

## Mutação
`bin/forge-mutante tests/mutantes/v049-merge-esperar-pareceres-5.json --base 0deee7c3` recusou (saída 2: "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado"; `base=0deee7c382f1… rev=f6de9eed56f5…`). Feito à mão, com `PYTHONDONTWRITEBYTECODE=1`, a mesma troca `de`→`para` do JSON (cada `de` casa 1 vez), os testes que o mutante declara e o arquivo restaurado a cada passo (controle verde antes: `OK`):
- E32 morreu (rc 1) · E33 morreu (rc 1) · E34 morreu (rc 1) · E35 morreu (rc 1) · E36 morreu (rc 1). Nenhum sobrevivente; nenhum equivalente declarado.
Ressalva: execução à mão, sem o placar nem o `base=` conferido pela ferramenta.

## CI
`gh api …/commits/f6de9eed…/check-runs` (o `gh pr checks` já mostra o head novo `ac504a71`, em que `bateria` e `bateria (pareceres)` falham só porque os pareceres daquele head ainda não estavam aprovados): suítes 1 a 10 de 10, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (pareceres)`, `bateria (suíte verde, falta parecer)`, `instalação (python 3.14)`, `teto de pulados`, `catraca` e `catraca (conferência)`: todos success; os demais skipped. Sem linha de suíte local (decisão do dono 13/12 15:56).
- ci: f6de9eed56f5be3ee2c1714f79f75fd85b3c1757 verde

Sem E2E de navegador nem acessibilidade: mudança de linha de comando. Sem janela de carga (não é rodada de velocidade).

## Achados
- A1 (recomendado) tests/test_fechar_esperar_pareceres.py:110 · herdado do parecer anterior (A2): A5 (`--admin`) guarda regressão, não prova vermelho; vira cartão depois do merge, não bloqueia.
