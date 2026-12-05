---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-merge-rotulo
commit: dd985ff72cde5b02d46f3f0eb0029cfb87fb78d5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-fechar-merge-rotulo (PR 1223, E1.488)

- ci: dd985ff72cde5b02d46f3f0eb0029cfb87fb78d5 verde
  O PR está em rascunho; `gh pr checks 1223` no head dd985ff7: tudo `pass`, fora `bateria (espera parecer)` (pendente: falta o parecer), os demais `skipping` são de push na develop.

## Critério → teste → resultado
O pedido não traz especificação de UX; as obrigações são as da regra FECHAR-MERGE-ESPERA-CLEAN (E1.478) e dos ataques A1.1 a A1.5.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Merge só depois de CLEAN; BLOCKED espera | test_merge_espera_o_estado_sair_de_blocked | BLOCKED, BLOCKED, CLEAN (merge depois da última leitura) | passou |
| Rascunho: estado lido só depois do pronto; UNKNOWN espera | test_rascunho_espera_o_estado_depois_do_pronto | ordem pronto, leitura, merge | passou |
| Prazo esgotado para sem merge | test_blocked_ate_o_fim_da_espera_para_sem_merge | --espera 0 | passou |
| Só CLEAN exato libera | test_estado_fora_da_lista_para_sem_merge | DIRTY, BEHIND, UNSTABLE, HAS_HOOKS, DRAFT, vazio, null, minúsculas, duas linhas | passou |
| Head do estado igual ao conferido | test_clean_de_outro_head_para_sem_merge | head diferente | passou |
| Leitura que falha (502 repetido) para | test_leitura_do_estado_que_falha_para_sem_merge | 3 tentativas de `ler` | passou |
| Merge recusado após CLEAN não se repete | test_recusa_do_merge_apos_clean_nao_repete | 1 merge, 1 leitura | passou |
| 6a relido depois da espera do estado | test_base_anda_durante_a_espera_do_estado_rele_o_6a | base que anda na 2.ª leitura | passou |

## Cenários e resultado real
- Afetados no head, `LC_ALL=C.UTF-8 python3 -m unittest tests.test_fechar_ready_espera_catraca tests.test_fechar`: `Ran 134 tests in 239.290s` / `OK`.
- Vermelho antes do verde, `forge-testes --vermelho de668e08cd0bb11daafc987c9ad58120594533e9 --modulos test_fechar_ready_espera_catraca`, rc=0:
  `vermelho: base=de668e08cd0b head=dd985ff72cde módulos=test_fechar_ready_espera_catraca (restrito por --modulos)`
  `revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-merge-rotulo.md`
  `contagem: não prova (passa na base)=10; prova (asserção)=8`
  Os 8 testes novos caem na base e passam no head; os 10 que passam na base são os anteriores ao PR.
- Bordas cobertas: estado em minúsculas, vazio, null, duas linhas (`CLEAN\nX`), 502 repetido, prazo esgotado, head diferente do conferido (leitura única de head no estado), base que anda durante a espera.
- Head que muda durante a espera: coberto pelo teste do head diferente, que para na leitura; o `ler_pr_antes_do_merge` relê o PR depois (E1.478).
- Mutação: não rodada nesta máquina por ordem do brief; fica para o CI (spec `tests/mutantes/v049-fechar-merge-rotulo.json`, 8 mutantes; M8 e M9 realinhados nas specs `v049-fechar-ready-espera-catraca*.json`).
- Falha conhecida, anterior ao PR: `test_fechar_faixas` cai de locale quando há `LANG` sem `LC_ALL`; fora do diff, não bloqueia. Rodei com `LC_ALL=C.UTF-8`.
- Acessibilidade e E2E de navegador: não se aplicam (CLI).
