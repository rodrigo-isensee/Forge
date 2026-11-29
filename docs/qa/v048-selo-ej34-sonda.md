---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-selo-ej34-sonda
commit: 38ce9041c61d448383ff2f196b1aa7517a348754
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 selo-ej34-sonda (PR 1017, E14.415, 1ª rodada)

Base 87b03dc79515. O diff toca bin/forge-check, bin/forge-testes, 2 specs de mutante antigas (trechos reancorados) e traz tests/test_brief_ej34_sonda.py com as specs M1 a M15.

## Achados
- A1 (bloqueante) tests/apoio_volta_unica.py:240 · o teto do corpus da volta única (6092831) estoura: o head mede 6094490 local e 6094950 no CI (parte 4/5), +1659 passos pelo código novo do forge-check; falha `test_corpus_nos_dois_hooks`; a base passa. Subir o teto com a prova, como no #888.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| EJ 34 não lê o exemplo da sonda/achado copiado do parecer 1011 | SondaComWorktreeDeExemplo.test_volta_com_a_sonda_e_o_achado_do_parecer_sela | só com Volta-de e --ref | passou (cai na base) |
| texto alterado, linha fora do achado, sem --ref, sem Volta-de seguem recusados | test_sonda_ou_achado_com_texto_alterado, test_worktree_fora_da_linha, test_sem_ref_ou_sem_volta_de | texto com 1 palavra diferente; sem ref | passou |
| recomendado decidido (1003) não barra a escrita | RecomendadoComCaminhoDeBriefs.test_volta_com_o_recomendado_decidido_nao_barra_a_escrita | decisão e texto alterados barram | passou (cai na base) |
| sha da sonda (1015) não é conferido; alterado ou de outro pedido, sim | SondaComShaDeOutroPr (5 testes) | espera alterada, outro pedido, sem ref | passou (2 caem na base) |

## Cenários e resultado real
- vermelho: `bin/forge-testes --vermelho 87b03dc79515dc72bef599f9c951622c322a85cd --modulos test_brief_ej34_sonda` deu `vermelho: base=87b03dc79515 head=38ce9041c61d módulos=test_brief_ej34_sonda`; `prova (asserção)=3`, `prova (API ausente)=1`, `não prova (passa na base)=8` (os 8 são os negativos, que guardam o que segue recusado e passam na base por desenho).
- mutação (lista conferida contra as linhas de guarda do diff, sem linha sem mutante): `bin/forge-mutante tests/mutantes/v048-selo-ej34-sonda.json tests/mutantes/v048-selo-ej34-sonda-2.json` deu M1 a M15 todos `morreu`, sem sobrevivente.
- afetados no head, verdes: test_brief_ej34_sonda (12), test_brief_sonda_escrita (13), test_citacao_p2 (24), test_volta_por_delta (117), tests/evals test_regressao_forma (31).
- CI do head 38ce9041: bateria (pareceres, passos, python 3.14, verificações longas), instalação, catraca e árvore já provada verdes; suíte partes 2, 3 e 5 verdes; 1/5 pendente na leitura; 4/5 vermelha só no teste do corpus (A1). A base, rodada à mão em cópia, passa esse teste.
- Sem a linha de CI verde: o CI do head não está todo verde.
