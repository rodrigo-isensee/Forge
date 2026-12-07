---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-orfa
commit: a9b9943327128090d1f3d0a6e3982a0bf214fb58
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: FECHAR-TRAVA-ORFA-NO-FATAL (PR 1289, E1.780)

- ci: a9b9943327128090d1f3d0a6e3982a0bf214fb58 verde

Sem UX nem API; a obrigação é o cartão E1.780: TERM, INT ou HUP só ao pid do forge-fechar com o passo 1 ou o recomeço do 2b em curso solta a trava por PR (R-QA). Diff: `bin/forge-fechar` (função `em_fundo`, 2 chamadas), `tests/test_fechar_trava_pr.py`, spec de mutantes, fragmento de changelog.

## Achados
- A1 (recomendado) tests/test_fechar_trava_pr.py:141 · HUP, citado no comentário do script, não tem teste próprio; só TERM e INT são exercitados. Cartão depois do merge, sem bloquear.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| TERM e INT ao pid, passo 1 preso | `test_term_e_int_ao_pid_com_o_passo_1_em_curso_soltam_a_trava` (143 e 130, trava solta, sem merge, rodada seguinte passa) | sinal só ao pid, filho vivo | passou; cai na base |
| TERM ao pid, recomeço do 2b preso | `test_term_ao_pid_com_o_recomeco_do_2b_em_curso_solta_a_trava` | idem, 2b | passou; cai na base |
| filho morto por KILL (erro fatal) solta a trava e devolve o código | `test_filho_do_passo_1_morto_por_erro_fatal_solta_a_trava` | código do filho preservado | passou; controle, passa na base (a base já soltava) |
| HUP | sem teste próprio: o trap de HUP é o mesmo de TERM e INT | n/a | ver A1 |

## Vermelho antes do verde (`forge-testes --vermelho 083fb382 --modulos test_fechar_trava_pr`, FORGE_SUITE_PROCS=1)
```
vermelho: base=083fb382f5fe head=a9b994332712 módulos=test_fechar_trava_pr (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-trava-orfa.md
...test_term_ao_pid_com_o_recomeco_do_2b_em_curso_solta_a_trava · H=ok · B=falha · prova (asserção)
...test_term_e_int_ao_pid_com_o_passo_1_em_curso_soltam_a_trava · H=ok · B=falha · prova (asserção)
...test_filho_do_passo_1_morto_por_erro_fatal_solta_a_trava · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=16; prova (asserção)=2
```
Nenhum teste cai no head. O terceiro teste é controle de regressão do `em_fundo` (os mutantes M2 e M3 só existem no head), não prova correção: coerente, pois o erro fatal já soltava a trava na base. O brief dizia que A1 a A3 caem na base; só dois caem.

## Mutantes (`tests/mutantes/v049-fechar-trava-orfa.json`)
`bin/forge-mutante` recusou pela carga ("load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado"). Rodei à mão numa cópia em /tmp, aplicando `de`→`para` de cada spec e o teste declarado, FORGE_SUITE_PROCS=1:
```
M1 morreu rc=1
M2 morreu rc=1
M3 morreu rc=1
M4 morreu rc=1
M5 morreu rc=1
```
Lista conferida contra o diff: as 3 linhas de guarda mudadas (`"$@" &`, `wait ... || rc`, `return "$rc"`) e as 2 chamadas têm mutante; nenhum sobrevive. Sem a linha oficial `base=` do forge-mutante.

## CI
`gh pr checks 1289` no head: todos verdes (suíte 1/10 a 10/10, instalação, catraca, teto de pulados, pareceres, passos); só `bateria (espera parecer)` pendente, que espera este parecer.
