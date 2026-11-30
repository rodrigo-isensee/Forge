---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-escopo-spec-n
commit: 0951497d9cc7c3d5f3b4497b493e586d7ca8784f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 ENTREGA-ESCOPO-SPEC-N-E-REALINHADOS (E14.604, classe C, volta 2, delta cf5543f9..0951497d)

Delta: `le_a_pasta_de_casos` passa a ler a árvore sintática (A1 da volta 1: texto `tests/hooks` em comentário ou string não isenta). O head remoto 886c67ce só soma o parecer de segurança sobre 0951497d.

- ci: 0951497d9cc7c3d5f3b4497b493e586d7ca8784f verde via 886c67ce05e5f7bc6318b85ab8a95de571261189

No run de 0951497d, `bateria (passos)`, `bateria (pareceres)`, as 5 partes da suíte, `teto de pulados`, `instalação` e `catraca` passam; `bateria` e `catraca (conferência)` esperam parecer.

## Achados
Nenhum. O A1 recomendado da volta 1 está resolvido: `le_a_pasta_de_casos` com um comentário `# ver tests/hooks` e `x="parecer"` devolve False; a forma por expressão de caminho (`F = Path(__file__).parent / "hooks"; F / "parecer"`) segue True.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Comentário, docstring ou string de dado com `tests/hooks/<pasta>` não isenta (A1) | `SoTextoNaoLe.test_s7_comentario_e_outras_formas_de_texto` (16 formas) | texto fora de expressão de caminho; fonte que não compila | passou (falha na base) |
| Testes reais que só citam a pasta (`test_forge.py`, `test_volta_por_delta.py`, `test_forge_check_entrega.py`) não isentam | `SoTextoNaoLe.test_s4_a_s6_testes_reais_que_so_citam_a_pasta` | pasta citada, não lida | passou (falha na base) |
| Teste real que lê a pasta segue isento (controle) | `SoTextoNaoLe.test_o_teste_real_que_le_segue_isento` | `test_hooks.py` (todas), `test_pesado_fila.py` (só `pesado`) | passou |
| Formas de leitura válidas: `/ "tests" / "hooks"`, `/ "tests/hooks"`, `__file__` com um `.parent`, nome atribuído, `.glob` | `Realinhados.test_le_a_pasta_de_casos` | `hooks/` da raiz, `parent.parent`, outra pasta, subpasta | passou |
| Os critérios das voltas anteriores seguem | demais `Realinhados` e `PelaConferencia` | ver parecer da volta 1 | passou (14 testes) |
| CI do head verde | `gh pr checks` | n/a | verde (ver `ci:`) |

## Execução
- Vermelho: `bin/forge-testes --vermelho cf5543f9 --modulos test_forge_check_entrega` · prova (asserção)=2 (`test_s4_a_s6_testes_reais_que_so_citam_a_pasta`, `test_s7_comentario_e_outras_formas_de_texto`), não prova (passa na base)=12 (testes que já existiam ou controles); nenhum cai no head.
- Arquivo mudado: `python3 -I tests/test_forge_check_entrega.py` · Ran 14 tests, OK.
- Catraca: `python3 -I tests/catraca.py` · rc=0. Custo: `python3 -I tests/test_afetados_catraca_custo.py` · Ran 22 tests, OK.
- Mutantes: `bin/forge-mutante --processos 4` com as 4 specs (`v048-entrega-escopo-spec-n.json`, `-2`, `-3`, `-4`) · `rev=0951497d9cc7` · M1 a M6, M8 a M27 `morreu` (M2 e M24 por `(erro)` com o controle verde), nenhum sobrevivente, rc=0. As linhas de guarda novas da função (11025 a 11054) têm mutante (M10 a M27).
- Não rodei a suíte inteira (é do CI do PR, ordem do dono 29/11 20:51).
