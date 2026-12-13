---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-exige-publicacao
commit: a685bd4b4c73dd76709bdcc2ac7670c816cad18c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 (E1.1779), PR 1432, PR-4 do desenho catraca-aprovado-forjado (`--publicacoes` no modo pareceres)

- ci: a685bd4b4c73dd76709bdcc2ac7670c816cad18c verde

`gh pr checks 1432` no head: bateria (passos, pareceres, python 3.14, verificações longas), instalação, teto de pulados, árvore provada e as 10 partes da suíte verdes. Fora da regra ficam `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho; o `catraca` vermelho vem da rodada velha, anterior ao head.

## O que o autor mudou nos testes do QA (conferido no diff `9c0a92ac..a685bd4b`)
| Mudança | Conferência | Resultado |
|---|---|---|
| A3: o status no contexto de QA ficou anterior ao do QA (`quando=2026-12-08T09:00:00Z`) | com o mesmo instante, o id maior faria o QA divergir e esconderia a espera do review; o caso segue provando a espera do contexto trocado (vermelho na base: B=falha) | aceita |
| A7 novo: `test_a7_status_failure_com_o_mesmo_texto_reprova` | só o `state` vira `failure`, com texto, comentário e descrição iguais; prova a guarda do M24 sozinha (vermelho na base: B=falha) | aceita |
| Ids da spec -4 de M1..M9 para M20..M28 | ids únicos no pedido com as specs -5 (M29..M36) e -6 (M37, M38); os trechos `de`/`para` e os testes não mudaram | aceita |

Também no diff do autor: marcas `@vermelho` tiradas (o PR-4 liga a opção), `base.txt` no lugar de `README.md` e git das fixtures por `sem_manutencao`; nenhuma afrouxa asserção.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 aprovado só em arquivo: nenhuma publicação ou um tipo só espera (rc 3); status de outro texto reprova; defeito domina a espera | `Abusos.test_a1_*` | falta x diverge | passou; vermelho na base |
| A2 status/comentário de outro PR e `commit:` da base trazida reprovam | `Abusos.test_a2_*`, `Ataques.test_a2_*` | PR, commit fora do PR | passou; vermelho na base |
| A3 contexto trocado espera | `Abusos.test_a3_status_de_outro_contexto_espera` | contexto | passou; vermelho na base |
| A4 autor do commit não prova autoria | `Abusos.test_a4_*` | autor | passou; vermelho na base |
| A5 só bot ou outra conta espera; fork com a conta do fork reprova | `Abusos.test_a5_*`, `ControlesDePontaAPonta.test_a5_fork_*` | conta | passou; vermelho na base |
| A6 comentário editado ou sumido reprova | `Abusos.test_a6_*`, `Ataques.test_a6_*` | hash do texto | passou; vermelho na base |
| A7 reprovado mais novo (head ou mesmo commit) e `failure` com o mesmo texto reprovam | `Abusos.test_a7_*` | estado, ordem | passou; vermelho na base |
| A8 leitura falha, JSON truncado ou aninhado, formas erradas, PR fora da forma, sem `--publicacoes` com aprovado: rc 1 | `LeituraFalha.*` (11 casos) | forma do JSON | passou; vermelho na base |
| Sem parecer que aprova, não lê as publicações | `LeituraFalha.test_sem_parecer_que_aprova_nao_le_as_publicacoes` | ramo sem aprovado | passou (controle; passa na base por desenho) |
| Legítimos: três publicados, riscos-aceitos com aceite, CRLF, outros comentários | `Legitimos.*`, `ControlesDePontaAPonta.*` | controle | passou |
| Os casos antigos do modo pareceres seguem com o veredito que provavam | `test_catraca` (`ParecerReprovadoBarraSempre`, `EsperaNaoEVermelho`, com `publicacoes_do_head`) | regressão | passou no CI (partes 1 a 10) |

## Provas
Carga (cgroup, sem `cpu.pressure`; `cpu.stat`), início e fim da rodada: `nr_throttled` 207543 → 207824, `throttled_usec` 10963754282 → 10969177051 (5,4 s em cerca de 7 min); o semáforo do `forge-mutante` informou load1/nproc 0.00 e 11 GB livres.

Vermelho (`bin/forge-testes --vermelho 8e4a68980303f1c9c902689bedfcbc8c0c01af8e --modulos test_catraca_autoria`):
```
vermelho: base=8e4a68980303 head=a685bd4b4c73 módulos=test_catraca_autoria (restrito por --modulos)
revertidos à base: changelog.d/v049-catraca-exige-publicacao.md, tests/catraca.py
contagem: não prova (passa na base)=30; prova (asserção)=24
rc=0
```
Os 30 que passam na base são `Ataques`, `Legitimos`, `ControlesDePontaAPonta` e um controle: chamam a função pura `conferir_publicacao`, que a base já tinha (PR-1), ou são controles verdes antes e depois; os 13 `Abusos` e 11 `LeituraFalha` de ponta a ponta caem na base.

Mutantes (`bin/forge-mutante tests/mutantes/v049-e1819-4.json tests/mutantes/v049-e1819-5.json tests/mutantes/v049-e1819-6.json --processos 3`), 19 mutantes, todos mortos, rc=0:
```
M20 · morreu · tests/catraca.py:2472   M21 · morreu · tests/catraca.py:2728   M22 · morreu · tests/catraca.py:2479
M23 · morreu · tests/catraca.py:2477   M24 · morreu · tests/catraca.py:2479   M25 · morreu · tests/catraca.py:2475
M26 · morreu · tests/catraca.py:2490   M27 · morreu · tests/catraca.py:2484   M28 · morreu · tests/catraca.py:2473
M29 · morreu · tests/catraca.py:2446   M30 · morreu · tests/catraca.py:2549   M31 · morreu · tests/catraca.py:2551
M32 · morreu · tests/catraca.py:2564   M33 · morreu · tests/catraca.py:2569   M34 · morreu · tests/catraca.py:2573
M35 · morreu · tests/catraca.py:2584   M36 · morreu · tests/catraca.py:2587   M37 · morreu · tests/catraca.py:2587
M38 · morreu · tests/catraca.py:2587
```
Cobertura (`bin/forge-mutante --cobertura --base 8e4a68980303f1c9c902689bedfcbc8c0c01af8e`): toda condição Python mudada em `tests/catraca.py` tem mutante declarado; nenhuma linha sem mutante.

`forge-check docs --base develop`: `docs: ok`, rc=0.

O passo do `ci.yml` que passa `--publicacoes` ao script (linha 739) já está na base; o diff do PR-4 não toca o workflow.
