---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-volta-selada
commit: 7b748f753cf3ad9ffa3e0348e193e592b6b0f2c0
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: volta-selada (BRIEF-VOLTA-CONTA-SEM-SELO, E14.374)

- ci: 7b748f753cf3ad9ffa3e0348e193e592b6b0f2c0 vermelho (suíte parte 1/5 e `bateria` falham no run 46263073196; o descendente 4be9d81f, que só muda docs/reviews e docs/security, falha igual)

## Achados
- A1 (bloqueante) tests/test_brief_volta_selada.py:1 · CI vermelho: test_testes_tocados.MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check falha, faltam no mapa FORGE_CHECK ("test_brief_volta_selada"); acrescentar o módulo à lista FORGE_CHECK em bin/forge-testes:164

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Gerar parte só de brief selado; rascunho recusado | test_rascunho_nao_serve_de_anterior, test_anterior_sem_selo_e_recusado | brief sem linha de selo | passou (vermelho na base) |
| Selo com outro sha256 não vale | test_selo_com_outro_sha_nao_vale | nome selado, conteúdo alterado | passou (vermelho na base) |
| Rascunho fora da numeração e do já tem volta, na geração | test_volta_parte_do_selado_e_ignora_o_rascunho | rascunho vizinho | passou (vermelho na base) |
| Idem na conferência | test_conferencia_ignora_o_rascunho_na_contagem | rascunho vizinho | passou (vermelho na base) |
| R-QA segue contando os selados | test_volta_selada_segue_contando, test_volta_selada_reconferida_nao_e_sucessora_de_si | selado conta; o próprio brief fora | passou; guarda de regressão, passa na base e morre pelos mutantes M2, M6, M19 |
| Mapa FORGE_CHECK lista o módulo novo | test_testes_tocados.MapaDoForgeCheck | módulo novo | FALHOU (A1) |
| Fixtures dos 7 testes antigos, doc autor-ate-o-merge | 11 módulos tocados e de volta | n/a | passou |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho 2bf69586 --modulos tests.test_brief_volta_selada` abriu com `vermelho: base=2bf69586f345 head=7b748f753cf3`; 5 provam (asserção) na base; 2 "não prova (passa na base)" (test_volta_selada_reconferida_nao_e_sucessora_de_si e test_volta_selada_segue_contando). O brief dizia 7 falhando na base; são 5, e os 2 restantes são guardas de regressão cobertas por mutante (não bloqueia).
- Mutantes: `bin/forge-mutante tests/mutantes/v048-volta-selada.json` → M1, M2, M4, M5, M6 morreram; `v0480-g1-1-uma-volta-3.json` → M16, M18, M19 (realinhado), M20, M22 morreram. `--cobertura --base 2bf69586`: 4 linhas de guarda mudadas, todas `coberta`.
- Módulos: 433 testes (volta, conferência, erros, estado, etapa e o novo) OK, 26 pulados herdados.
- CI do head: verdes `bateria (passos)`, `(python 3.14)`, `(verificações longas)`, `(pareceres)`, instalação, suíte partes 2 a 5 e `catraca (conferência)`; vermelhos a suíte parte 1/5 (A1) e, por consequência, `bateria`.
