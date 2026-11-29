---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-selo-ej34-sonda
commit: 15c276c77bf437cd9fb1fee09a5af54a5be4215e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 selo-ej34-sonda (PR 1017, E14.424, volta 1, delta até 15c276c7)

Base 87b03dc79515. O diff toca bin/forge-check, bin/forge-testes, 2 specs de mutante antigas (trechos reancorados) e traz tests/test_brief_ej34_sonda.py com as specs M1 a M15.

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
- volta 1, delta 38ce9041..15c276c7 (`forge-check parecer delta`: no meu domínio só tests/apoio_volta_unica.py e tests/provas/v0479-corpus-custo.md; bin/forge-check não mudou): MEDIDA_DO_CORPUS interpretador 6092831 -> 6094490 (+1659; total sobre 5897219 = +24011, 0,407%, abaixo de 0,5%), com a linha de histórico e a prova.
- A1 da 1ª rodada resolvido: `python3 -m unittest tests.test_hooks_volta_corpus` no head: 34 testes, OK. Medida minha: com o teto em 6094489 o teste cai com `6094490 interpretador, acima do teto de 6094489`; a medida bate com a do autor (exata, ruído 0). Árvore devolvida ao estado do head.
- A2 recomendado do review (bin/forge-check:9755) não é do meu domínio; vira cartão pelo tech-lead.
- ci: 15c276c77bf437cd9fb1fee09a5af54a5be4215e verde (gh pr checks: suíte partes 1/5 a 5/5, instalação, python 3.14, passos, verificações longas, teto de pulados, árvore já provada e catraca (conferência) verdes; fora bateria (pareceres), bateria e catraca, que esperam parecer ou rótulo).
