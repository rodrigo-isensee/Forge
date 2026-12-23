---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-sem-marca
commit: 728039d7ae70c04c84621640429df7c28f1ebd82
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 VD-3 sem marca (PR 1641, E1.3209 e E1.3215)

- ci: 728039d7ae70c04c84621640429df7c28f1ebd82 verde
`gh pr checks 1641` no head 728039d7 (confere com `gh pr view`): suíte 3.12 partes 1 a 10, teto de pulados, instalação 3.14, mutação das specs do diff (`v049-vd3-sem-marca`, `-2`, `-3`, `-4` e `v049-e1819-3b-4`), passos, pareceres, verificações longas e conferência da catraca: pass; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam este parecer e o rótulo do dono.

afrouxamento real: não. O diff aperta: a prova de atraso e a de projeto se procuram nas cópias de estado, não pelo marcador `.forge/versao`; o cache que não é arquivo deixa de valer `ok`.

## Critério → teste → resultado
Sem especificação de UX (correção de controle). Obrigações do cartão VERSAO-NOVA-FORJADA-DERRUBA-VD3 (famílias A6 e A8 de `docs/kanban/ataques-vd3-sem-marca-2112.md`).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem o marcador `.forge/versao`, o cache do doutor em `copias_de_estado` ainda prova a defasagem (clone da área, worktree fora de `.forge/wt`) | `Abuso.test_a1_renomear_o_marcador` a `test_a7`, `test_p2_worktree_ligada_fora_de_forge_wt`, `test_p10_clone_sem_o_marcador_do_projeto` | marcador removido pelo agente | passou; vermelho na base |
| `e_o_forge` é falso com a prova do doutor presente, mesmo com o manifesto do Forge (A8) | `Abuso.test_a8_renomear_e_manifesto_do_forge` | manifesto copiado ou renomeado | passou; vermelho na base |
| Cache vazio, `{}` ou `null` (placeholder do sandbox e do hook) não prova nem tira o Forge | `Legitimo.test_l4_clone_do_forge_com_cache_vazio`, `test_l2`, `test_l7`, `test_l8` | arquivo vazio | passou (protege falso positivo; passa na base por desenho) |
| Cache que é pasta, link quebrado ou FIFO: erro, nunca `ok`; FIFO não é lido | `RamoDeFalha.test_cache_que_e_pasta_nao_vale_ok`, `test_cache_fifo_nao_e_lido` | não arquivo | passou; vermelho na base (asserção) |
| Cache não vazio tira o Forge; vários caches valem o mais grave | `RamoDeFalha.test_cache_que_nao_e_vazio_tira_o_forge`, `Abuso.test_p10_clone_com_placeholder_proprio_vale_o_mais_grave` | cache duplo | passou; vermelho na base (exceção) |
| Versão desligada: com marcador sem cache, `erro`; sem marcador, `ok` | `RamoDeFalha.test_desligada_sem_cache_*` | desligada | passou (comportamento preservado) |
| `autorias` lê a pasta de controle do clone da área | `Abuso.test_p11_a9_autoria_do_clone_na_pasta_de_controle`, `Autorias.*` | cópia principal e clone | passou |
| Corpus dos hooks dentro da alçada de custo (+0,498%) | `tests/apoio_volta_unica.py` (`MEDIDA_DO_CORPUS`) e `tests/provas/v0479-corpus-custo.md` | teto de +0,5% | passou no CI (suíte parte 4/10 verde) |

## Cenários e resultado real
- Módulo novo, local: `python3 -I tests/test_vd3_sem_marca.py` rodou 35 testes, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho 7c1ae84bbe291c7336ecc1bfc82e6422d63d309d --modulos test_vd3_sem_marca`. Contagem: 16 provam por asserção, 1 por exceção, 18 passam na base (os `Legitimo` e os de comportamento preservado, que guardam falso positivo e ramo antigo; não são teste de correção). O veredito é por teste: há prova e nenhum cai no HEAD (H=ok em todos).
- Mutação: `bin/forge-mutante --cobertura --base 7c1ae84b` lista as linhas de guarda mudadas (`bin/forge-check` 13621, 13622, 13624) como cobertas por mutante declarado, e as duas movidas como isentas com a justificativa. A rodada local dos mutantes não executou: o semáforo da máquina recusou (load1/nproc 1.00 acima do teto 0,75, e o semáforo indisponível no sandbox). Sem veredito local; a prova de mutação é a do CI do mesmo head: os cinco checks `mutação (specs do diff)` estão verdes (sobrevivente reprova o check).
- Tamanho: o código fora de teste em `bin/forge-check` soma cerca de 50 linhas líquidas, abaixo do teto de 150 do brief do tech-lead.
- Acessibilidade e E2E de navegador: não se aplicam (CLI do Forge).
- Janela de carga: não é teste de velocidade nem E2E; sem janela exigida.

## Observação
Escopo do diff conferido contra o cartão: `bin/forge-check`, `bin/forge-testes` (registra o módulo novo), teste e mutantes novos, apoio e prova do custo do corpus (entram por decisão técnica resselada no brief da E1.3215). O que não vi aqui: o rótulo do dono da catraca e a segurança, que são de outros portões.
