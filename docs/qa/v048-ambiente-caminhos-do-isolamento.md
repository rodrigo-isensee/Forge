---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ambiente-caminhos-do-isolamento
commit: 70fd6881fce8f0735b703649b02aea97f6503cb7
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048-ambiente-caminhos-do-isolamento, volta 1 (E14.1419)

Delta de 8d7a5d71 para 70fd6881: A1 e A2 da segurança (só o home é seguido; a prova exige ponto de montagem) e o corte em duas partes (a abertura do jarvis e do jarvis-forge sai para a branch -abertura). Nada ficou menos protegido: o atalho para a área persistente agora vira conflito (antes era seguido), a prova passou a exigir ponto de montagem e conteúdo vazio por dentro, e as pastas seguem escondidas. Limite herdado: o bwrap real não roda no sandbox (`Creating new namespace failed`), então a leitura de `/proc/self/mountinfo` é provada só com o bwrap emulado; a prova real fica para o CI e o dono.

- ci: 70fd6881fce8f0735b703649b02aea97f6503cb7 verde
- suíte: 70fd6881fce8f0735b703649b02aea97f6503cb7 rc=0 módulos=test_preparar_estacao

## Achados
- A1 (bloqueante) scripts/preparar-estacao.sh:499 · linha de guarda mudada sem mutante: trocar `if dentro_do_home "$alvo"; then` (aperto go-rwx do destino existente) por `if true; then` sobrevive; `tests.test_preparar_estacao` 25 testes OK. Declare o mutante com teste (destino existente fora do home não é chmodado) ou como equivalente justificado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: só o home é seguido (atalho para a área persistente = conflito, nada criado) | `test_atalho_para_a_area_persistente_nao_e_seguido` | persistente fora do home | passou; vermelho na base 8d7a5d71 (B=falha) |
| A1: atalho para fora do home segue conflito | `test_atalho_plantado_para_fora_do_home...`, `test_atalho_cuja_pasta_pai_sai_do_home...` | fora do home | passou |
| A2: ponto de montagem exigido | `test_prova_nao_da_verde_falso_com_pastas_vazias_e_isolamento_que_nao_esconde` | pasta vazia sem esconder | passou |
| Conteúdo visível mesmo montado reprova | `test_prova_nao_da_verde_falso_se_o_conteudo_aparece_mesmo_montado` | montado mas visível | passou |
| Corte: abertura fora deste PR | diff: `scripts/jarvis`, `scripts/jarvis-forge` sem a prova; `test_isolamento_caminhos.py` removido | n/a | conferido no diff |
| Pastas seguem escondidas | testes de "não escondeu", M3 e M11 | agentes sem acesso | passou |

## Provas
- `python3 -m unittest tests.test_preparar_estacao.CaminhosDoIsolamento`: 16 testes OK; módulo todo: 25 OK.
- `forge-testes --vermelho 8d7a5d71 --modulos tests.test_preparar_estacao`: `vermelho: base=8d7a5d71554d head=70fd6881fce8 módulos=test_preparar_estacao`; 1 teste prova (asserção), o de A1 da área persistente; os demais passam na base. Os de A2 passam na base porque o bwrap emulado novo (que registra montagens) vem junto no HEAD; a prova de A2 é o mutante M11.
- `bin/forge-mutante tests/mutantes/v048-ambiente-caminhos-do-isolamento.json` (12 mutantes): M1 a M12 todos `morreu` (preparar-estacao.sh:512,516,507,503,579,471,562,557,549,599,559,487). Sobrevivente fora da lista: o de A1 acima.
- `forge-mutante --cobertura --base 351dd093...`: `não coberto: scripts/preparar-estacao.sh` (confere com A1).
- `gh api .../commits/70fd6881.../check-runs`: suítes 1/10 a 10/10, bateria, catraca, instalação, teto de pulados: success. O head do PR avançou para e7706870 (só parecer), sem checks próprios ainda.
