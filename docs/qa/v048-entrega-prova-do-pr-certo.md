---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-prova-do-pr-certo
commit: 5c1bbefe471e288e22209167c90f116ace5bd35b
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 entrega confere que a prova é do PR certo (E14.728, PR 1063, classe C, E14.771, 1ª rodada)

Escopo `c7616aea..5c1bbefe`: `bin/forge-check` (`provas_da_entrega`, `motivo_da_prova`, `motivo_da_mutacao`, `motivo_do_pronto`, `pedidos_das_specs`), `tests/test_meta85_entrega.py` (+11 testes), duas specs de mutante, fragmento do changelog. Plano lido da especificação do E14.728 (a prova de mutação é do pedido e do head certos; o pronto rodou testes), sem partir do código do autor.

- ci: 5c1bbefe471e288e22209167c90f116ace5bd35b verde
- Nota do ci: no head, as 5 partes da suíte, bateria (passos, python 3.14, verificações longas), instalação e catraca (conferência) passaram; o único check não verde é "espera em andamento (CI)", job de espera cancelado pelo run do descendente 305a4419 (commit só do parecer de segurança); "bateria (pareceres)" falha no descendente por falta de parecer aprovado, fora do head testado.

## Achados
- A1 (bloqueante) bin/forge-check:3755 · Na volta (--desde) pedidos_das_specs lê só as specs do delta: com a spec do pedido commitada antes da conferida, o log legítimo reprova (de outro pedido) e o log sem a linha forge-mutante passa só com head=. Ler as specs de base-sha..head; testes nos dois sentidos.
- A2 (recomendado) bin/forge-check:3836 · Uma linha de qualquer spec do diff com o mesmo pedido basta: rodada parcial (--ids) ou de outra spec do mesmo pedido passa. Conferir spec=<sha256> da linha contra os blobs das specs da branch e recusar "só os ids:".

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Log de mutação de outro pedido com head= colado reprova (caso do PR 1051) | `test_mutacao_de_outro_pedido_com_head_colado_reprova`, `test_linha_do_mutante_sem_spec_no_diff_reprova` | pedido fora das specs do diff | passou |
| Log de outro head (rev) reprova | `test_mutacao_de_outro_rev_reprova` | rev diferente de head[:12] | passou |
| Spec no diff exige a linha do forge-mutante | `test_spec_no_diff_sem_a_linha_do_mutante_reprova` | linha ausente | passou |
| Spec ilegível ou que não é objeto não dá pedido | `test_spec_ilegivel_nao_conta`, `test_spec_que_nao_e_objeto_nao_conta` | JSON inválido, lista | passou |
| Pronto sem testes rodados ou com "suíte não roda" reprova | `test_pronto_sem_testes_rodados_reprova`, `test_pronto_que_diz_suite_nao_roda_reprova` | Ran 0, envio leve | passou |
| Caminho feliz (pedido e head certos; N passed do pytest) | `test_mutacao_do_pedido_e_do_head_certos_passa`, `test_pronto_com_passed_do_pytest_passa` | n/a | passou |
| Volta com --desde: prova do pedido cuja spec veio antes da conferida | sonda própria S1/S2 (abaixo; sem teste no PR) | spec fora do delta | FALHOU (A1) |

## Execução
- `python3 -m unittest tests.test_meta85_entrega` · Ran 22 tests, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_meta85_entrega` · revertidos à base: bin/forge-check e o fragmento; contagem: prova (asserção)=8 (os 8 testes novos que reprovam), não prova (passa na base)=14 (os 3 positivos novos, por desenho, e os 11 anteriores). Nenhum cai no HEAD.
- `bin/forge-mutante tests/mutantes/v048-entrega-prova-do-pr-certo.json` · rev=5c1bbefe471e; EP-M1 a EP-M8 morreu.
- `bin/forge-mutante tests/mutantes/v0479-meta85-forge-check.json` (specs de pedidos diferentes não rodam juntas) · M1 a M8 morreu.
- `bin/forge-mutante --cobertura --base c7616aea…`: as 8 condições novas cobertas; só a linha "spec editada" do M4 de outro pedido (v0479): justificado, pois só acompanha a nova assinatura (opcao, pedidos), o trecho de tem de existir no arquivo, e o M4 segue morrendo. Nenhum afrouxamento.
- Sonda S1/S2 (arnês de `test_meta85_entrega` com `gravar_pedido([c1])`: spec p-certo e código em c1, depois só código; `entrega --desde c1`): S1 log legítimo (pedido=p-certo rev=head12) rc=1, "a linha do forge-mutante é de outro pedido (pedido=p-certo, fora das specs do diff)"; S2 log só com head= e rc=0, rc=0 sem pendente. Reproduz o A1 da segurança.

## Bugs
- BUG-1 (média, dono: tech-lead): o A1, no mesmo ponto; contorno: editar o log, o que a ferramenta passa a ensinar. Sem arquivo em `docs/qa/bugs/`, o achado A1 é o registro.

## Não coberto
Acessibilidade e E2E: n/a (controle de linha de comando). Forja deliberada (reescrever pedido=, rev= e Ran n tests à mão): fora do alcance, a defesa é o revisor rodar a mutação no head.
