---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: 56beb4474495f64345fb23ad8b19098c573adc6a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049-mutante-cobertura-yaml (E1.957, PR 1319)

- ci: 56beb4474495f64345fb23ad8b19098c573adc6a verde

## Critério → teste → resultado
| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `if:`/`run:` novo é guarda; coberta ou sem mutante rc 1 | test_yaml_if_novo_sem_mutante_sai_1_e_com_mutante_sai_coberta | `- if:`, `.yaml` | passou |
| bloco `run: \|` sai uma vez, 1.ª linha nova | test_yaml_bloco_de_run_sai_uma_vez_pela_primeira_linha_nova | bloco, 2 chaves seguidas | passou |
| comentário, `name:`, `with:`, `ifx:` são texto, fora do rc | test_yaml_outra_chave_e_comentario_saem_como_texto | `# if:`, `#run:` | passou |
| tabulação col. 0 = não coberto; YAML estranho não quebra; shell intocado | test_yaml_com_tabulacao_ou_invalido_nao_quebra | `if: [` inválido | passou |
| rc só endurece | leitura: só `sem mutante` de guarda vira rc 1 (linha 1071); tabulação passa de texto (rc 0) a não coberto (rc 0) | n/a | passou |

## Cenários e resultado real
- Cópia própria, head 07cb3980 = head do PR. `python3 -m unittest tests.test_forge_mutante.Cobertura`: 64 testes OK.
- Mutantes, `FORGE_SUITE_PROCS=1 bin/forge-mutante tests/mutantes/v049-mutante-cobertura-yaml.json`: M1 a M8 `morreu`, rc 0.
- `bin/forge-mutante --cobertura --base 74eae991`: as 8 linhas de guarda novas (800, 802, 804, 805, 829, 831, 834, 846) `coberta`; nenhuma sem mutante.
- Vermelho, `bin/forge-testes --vermelho 74eae991 --modulos test_forge_mutante`: `contagem: não prova (passa na base)=199; prova (asserção)=4` (os 4 testes novos).
- Sonda direta de `guardas_do_yaml`: `if :` com espaço, `- - if:`, `run: >`, `run:` sem valor e âncora com `if:` em linha própria são guarda; aspas, fluxo e `? if` não (A1).
- CI: `gh pr checks 1319` no head 07cb3980: tudo pass; só `bateria (espera parecer)` pendente, que espera este parecer.

## Volta 1 (delta 07cb3980..d0759676, E1.965)
- A1 da rodada anterior fechou com teste: test_yaml_chave_entre_aspas_em_fluxo_com_tag_ou_complexa_e_guarda cobre "if", 'if', 'run', !!str if, &a if, ? if, {if: x}, &a {if: x} e {'run': ..} (sem mutante, rc 1) e os que seguem texto; o limite `if: *c` está na ajuda, no docstring e em referencia.md.
- Tabulação em comentário: test_yaml_comentario_com_tabulacao_nao_esconde_a_guarda. Isenta no YAML: test_yaml_guarda_sem_mutante_aceita_isenta_como_a_condicao_python (isenta, não cruza e velha). O rc só endurece ou fica igual: a isenta troca `sem mutante` (rc 1) por `isenta` (rc 0) só com trecho declarado na spec.
- `python3 -m unittest tests.test_forge_mutante.Cobertura`: 67 testes OK.
- `FORGE_SUITE_PROCS=1 bin/forge-mutante` nas duas specs: M1 a M13 `morreu`, rc 0.
- `--cobertura --base 74eae991`: nenhuma linha sem mutante; `--base 07cb3980`: as linhas 808, 811, 813, 814, 858, 860 `coberta`.
- Vermelho: `bin/forge-testes --vermelho 07cb3980 --modulos test_forge_mutante`: `contagem: não prova (passa na base)=202; prova (asserção)=4`.
- CI do head d0759676: `gh pr checks 1319` tudo pass; só `bateria (espera parecer)` pendente.

## Volta 2 (delta d0759676..45e65e9d, E1.974)
- Delta lido: `bin/forge-mutante` (CHAVE_DE_GUARDA, CHAVE_EM_FLUXO, COMENTARIO e o corte do comentário), `tests/test_forge_mutante.py`, as specs -2 e -3 e `skills/qa-testing/referencia.md`.
- Nenhuma combinação escapa: sonda própria de `guardas_do_yaml` com 33 entradas além do teste gerado (6 posições x 20 decorações), entre elas `[[run: x]]`, `[{if: x}]`, `[? if]`, `{? run , a: 1}`, tag e âncora em qualquer ordem, `!<tag:...>`, `"if"` e `"\x69f"` em mapa e sequência, vírgula no início de linha de continuação, `,` sem espaço, comentário no meio de fluxo multilinha. Todas saem guarda. Só `'\x69f'` (aspas simples, literal no YAML) e o comentário real fora de aspas saem texto, certo.
- O corte do comentário não abre fuga: só age na linha sem aspas e só em `#` precedido de espaço ou tabulação, que o YAML lê sempre como comentário; com aspas na linha o `#` não corta. Resíduo conservador: apóstrofo em comentário (`# it's {if: x}`) mantém a linha como guarda (falso positivo que endurece o rc; limite escrito no docstring).
- rc só endurece: o corte só tira o falso positivo do comentário real, que não é guarda; as demais mudanças só somam chaves reconhecidas como guarda.
- `python3 -m unittest tests.test_forge_mutante.Cobertura`: 70 testes OK.
- `FORGE_SUITE_PROCS=1 bin/forge-mutante` nas 3 specs: 20 de 20 `morreu`, rc 0 (os 7 novos nas specs -2 e -3).
- `bin/forge-mutante --cobertura --base d0759676`: as linhas 821 e 822 `coberta`; nenhuma `sem mutante`.
- Vermelho: os 3 testes novos contra o `bin/forge-mutante` de d0759676 (cópia em `$TMPDIR`): `FAILED (failures=52)`; `bin/forge-testes --vermelho d0759676 --modulos test_forge_mutante` rc 0, 290 s.
- CI do head 45e65e9d (run 48062612406): todos os jobs success, `bateria (verificações longas)` e `teto de pulados` inclusos.

## Volta 3 (delta 45e65e9d..127213e1, E1.978)
- Delta lido: `bin/forge-mutante` (CHAVE_DE_GUARDA, CHAVE_EM_FLUXO linear, TAG_LARGA), `tests/test_forge_mutante.py`, specs -2, -3 e -4.
- `python3 -m unittest tests.test_forge_mutante.Cobertura`: 72 testes OK (FORGE_SUITE_PROCS=1).
- Vermelho: os 2 testes novos contra o `bin/forge-mutante` de 45e65e9d (cópia): chave explícita `FAILED (failures=6)`, tag e tempo linear `FAILED (failures=3)`; no head, OK.
- `FORGE_SUITE_PROCS=1 bin/forge-mutante` nas 4 specs: M1 a M26 `morreu`, rc 0 (M21 a M26 novos).
- `bin/forge-mutante --cobertura --base 45e65e9d`: linha 828 `coberta` (M10, M24); specs -2 e -3 `spec editada`; nenhuma `sem mutante`.
- Nenhuma combinação escapa: sonda de 24 chaves explícitas multilinha (`? "i\`, `? |`, `? >`, com tag, âncora, `- ?`, `- - ?`, dentro de `{`, `[`, `, ?`) todas guarda; `? "ab" #c`, `? 'i`, `? nome |`, `? a > b` texto (certo).
- Linhas de fluxo com tag: nenhuma deixou de ser guarda. Fuzz de 150 mil linhas `- <tokens de fluxo>` e grade de 476 combinações tag x prefixo x chave, antigo contra novo: 0 linhas guarda no antigo e texto no novo; o novo só soma (`{!a, ? "i\` e 3 parecidas). O rc só endurece.
- Sem caso quadrático: 3 mil a 100 mil repetições de `, !a`, `,!a`, `, &a !b,c`, `, ? !a`, `, !a,&b`, `, !!a,b` em `[` e `{`, nenhuma acima de 0,3 s; `? "` com 30 mil `a\`, `\` e `, ? "` abaixo de 0,02 s.
- ci: `gh pr checks 1319` no head 127213e1: tudo pass; só `bateria (espera parecer)` pendente.

## Volta 4 (delta 127213e1..dea12bd2, E1.986)
- Delta lido: `bin/forge-mutante` (TAG_LARGA só na `!`; CHAVE_DE_GUARDA com `?` sem chave na linha e `? if # c`), `tests/test_forge_mutante.py`, specs -3 e -4 e a spec principal.
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_forge_mutante.Cobertura`: 73 testes OK.
- Vermelho: `bin/forge-testes --vermelho 127213e1 --modulos test_forge_mutante`: `contagem: não prova (passa na base)=209; prova (asserção)=3` (chave abaixo ou com comentário, âncora no fluxo e o teste que as junta); nenhum cai no head.
- `FORGE_SUITE_PROCS=1 bin/forge-mutante` nas 4 specs: os 31 mutantes `morreu`, rc 0 (cinco novos, nas linhas 800, 801, 802, 802 e 833, e quatro com texto atualizado).
- `bin/forge-mutante --cobertura --base 127213e1`: a linha 833 `coberta`; nenhuma `sem mutante`.
- Fuzz de várias linhas do autor (`fuzz2.py`, antigo contra novo, 2 sementes, 3318 casos com PyYAML como oráculo): escapa 0, perdeu 0.
- Sonda própria (22 mil linhas `- <átomos de fluxo, tag, âncora, ?, comentário>`, PyYAML como oráculo): perdeu 0 (o novo só soma). Escapam 68, todos `- ? ? if` (chave explícita dentro de chave explícita); a base 127213e1 também os deixa passar, e o `if` fica dentro de uma chave de mapa, não é a guarda do passo; fora do delta e do rc, não bloqueia.
- Tempo linear: 30 mil repetições de `, &a`, `, !a` com `k: &q`, `,&a,!b`, `? &a` e `- ? !a`, cada uma abaixo de 0,05 s.
- rc só endurece: a linha nova vira `sem mutante` só onde antes era texto e agora é guarda; nenhuma guarda deixou de ser guarda.
- CI do head dea12bd2 (`gh pr checks 1319`): tudo pass; só `bateria` e `bateria (pareceres)` pendentes, que esperam os pareceres.

## Volta 5 (delta dea12bd2..56beb447, E1.998)
- Delta lido: `bin/forge-mutante` (CHAVE_DE_GUARDA com quantificadores possessivos, TAG_OU_ANCORA_LARGA como 3.ª releitura, docstring), `tests/test_forge_mutante.py`, specs -3 e -4. O remoto avançou depois só com os pareceres de review e segurança (docs/reviews, docs/security); código igual.
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_forge_mutante.Cobertura`: 73 testes OK (43 s).
- `FORGE_SUITE_PROCS=1 bin/forge-mutante` nas 4 specs: os 32 mutantes `morreu`, rc 0 (um novo, na linha 836, e dois com texto alinhado, nas linhas 800 e 835).
- Sonda própria (`qa-engineer-231/p.py`, 60 mil linhas de fluxo com átomos `{ [ , !a &a &b ? if: run: # aspas !!str`, mais pares de linhas, antigo dea12bd2 contra novo): regressões 0 (nada que era guarda virou texto), ganhos 33 (só endurece); `- {&a,b !a,&b !a,b run: v}` sai `sem mutante` no novo e texto no antigo.
- Sem caso quadrático: `?` ou `? &a` com 200 mil espaços, `- ? !a` com 200 mil espaços, `&b` e mais 200 mil, 40 mil `, &a !b,c`, 40 mil `, &a,!b ` e 40 mil `&a,b !a,`: cada uma entre 0,01 s e 0,06 s.
- rc só endurece: a possessividade só tira o retrocesso, não muda o que casa; a 3.ª releitura só soma chaves reconhecidas.
- CI do head 56beb447 (`gh pr checks 1319`): tudo pass; só `bateria (espera parecer)` pendente, que espera este parecer.
