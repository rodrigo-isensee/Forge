---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-d-escopo-entrega
commit: b5d99926cc80bf3edbe66942455160867955e012
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 grupo D, corte 1 (escopo da entrega: teste no head e spec realinhada)

- ci: b5d99926cc80bf3edbe66942455160867955e012 verde

PR 1145 em rascunho (`isDraft` true). `gh pr checks 1145`: tudo verde no head fora `catraca`, que o brief manda excluir (espera o parecer). O `catraca` vermelho (job de 5 s, passo "Conferência verde") leu o run `46968835795`, cujo passo "Rodada mais nova no mesmo head decide" falhou; a rodada mais nova do mesmo head (`46968924861`, `catraca (conferência)` e `(espera rótulo)`) passou. É leitura do run anterior à conferência nova, não defeito do código; ele se refaz quando o run novo for lido (ou no rerun, com motivo escrito).

## Achados
- A1 (recomendado) bin/forge-check:11646 · a fiação da `base_sha` até `escopo_declarado` (conferência e `escopo_das_voltas`) não tem teste próprio: tirar `base_sha` ali sobrevive aos testes de `escopo_declarado` (Q1, Q2, Q3 sobreviveram com o teste citado); sem a base a spec realinhada some em silêncio.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ENTREGA-ESCOPO-SPEC-N-E-REALINHADOS: teste `tests/test_*.py` presente no head conta | `TesteESpecRealinhados.test_teste_no_head_conta_e_o_apagado_segue_fora` | apagado no head, subpasta, não `.py`, fora de `tests/` | passou (H ok, base erro) |
| spec de outro pedido realinhada conta | `test_spec_de_outro_pedido_realinhada_conta` | declarado por arquivo e por pasta | passou (H ok, base erro) |
| spec que não é só realinhada segue fora | `test_spec_que_nao_e_so_realinhada_segue_fora` | mutante a menos, id, arquivo, pedido, não-JSON, sem mutantes | passou (H ok, base erro) |
| spec fora do declarado, nova ou sem base segue fora | `test_spec_fora_do_declarado_nova_ou_sem_base_segue_fora` | arquivo mutado fora do declarado, spec nova, `base` None | passou (H ok, base erro) |
| o oráculo do portão não conta (NUNCA_PATCH_DO_DONO) | `test_conf_escopo.PatchDoDono.test_c4_c13_...` (mata M8) | `tests/test_oraculo_*` | passou |

## Provas
- Vermelho antes do verde: `bin/forge-testes --vermelho 268766eab20bcc40f606f98967895ffbf6daabd9 --modulos test_forge_check_entrega` → `vermelho: base=268766eab20b head=b5d99926cc80`; revertidos à base `bin/forge-check` e o fragmento; os 4 testes novos de `TesteESpecRealinhados` `H=ok · B=erro · prova (exceção)`; os 14 anteriores `não prova (passa na base)` (esperado, já existiam). Saída 0.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-grupo-d-escopo-entrega.json` → M1 a M8 todos `morreu` (M6 por erro do teste sob o mutante, com o controle verde). Sem sobrevivente.
- Cobertura: `bin/forge-mutante --cobertura --base 268766eab20bcc40f606f98967895ffbf6daabd9` → as linhas 11280, 11305, 11306, 11307 e 11325 `coberta`; nenhuma condição mudada sem mutante.
- Revisão do diff: a guarda do oráculo (`NUNCA_PATCH_DO_DONO`) vale antes do `cat-file`; spec ausente na base, JSON inválido ou git que falha dão conjunto vazio (falha fechada).
- Mutantes extras Q1 a Q3 (fiação da base): sobreviveram aos testes de `escopo_declarado`; a rodada com os módulos de conferência foi interrompida pelo ambiente e não vale veredito (A1, recomendado).
