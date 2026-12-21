---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutantes-teste-resolve
commit: e590db9fdea8a4ab021af8d9e4bde6e2c427b32a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3071), PR 1616, specs do lote 2a apontam o teste que existe hoje

## Rodada 1 (E1.3071, head e590db9f)
Escopo: o diff `b9d8ba9a..e590db9f` tem 4 commits e 5 arquivos: as specs `tests/mutantes/impl-forge-check-a.json`, `tests/mutantes/lote-m8-mapa.json`, `tests/mutantes/v049-mescla-automatica-c3.json` e `tests/mutantes/vel-p1p10.json` (10 linhas a mais, 6 a menos), e o fragmento `changelog.d/v049-mutantes-teste-resolve.md`. Não há linha de código: o teto do H1 não se aplica. A spec `k164-mesma-base` saiu do lote no último commit e não aparece no diff líquido, como o fragmento diz.

- ci: e590db9fdea8a4ab021af8d9e4bde6e2c427b32a verde via d0fa6cc9430d3b8533b20928df3e33e197684cb0
  - `gh pr checks 1616` (run 50625199369, headSha e590db9f, conclusion success): a suíte 1 a 10, as verificações longas, os passos, python 3.14, a instalação, o teto de pulados, a árvore provada, `mutação (lista das specs)`, as quatro `mutação (specs do diff)`, `bateria (suíte verde, falta parecer)` e `catraca (conferência)` estão em `pass`. Só `bateria (espera parecer)` segue pendente.
- `bin/forge-mutante --conferir --todas` no head: sobram só as 4 linhas "teste declarado não resolve" da `k164-mesma-base` (`Hooks sem test_fixtures`), o número que o fragmento promete.
- Os nomes antigos não existem mais em `tests/` (busca por `def <nome>`): `test_caminho_que_nao_existe_volta_como_foi_dado`, `test_modulo_de_teste_no_diff_cai_na_completa_com_o_motivo_sem_mapa`, `test_parecer_da_branch_noutro_nome_vale_como_no_forge_check_pr` e `test_equivalente_sem_justificativa_ou_com_testes_e_invalido`. Os nomes novos existem, nas classes que a spec declara.
- Testes novos declarados, rodados com ambiente limpo: `tests.test_testes_tocados.Vermelho.test_vermelho_com_spec_e_fixture_no_diff_roda_so_o_plano_do_mapa` e `tests.test_pedido_fora.Fora.test_pedido_e_brief_na_raiz_de_brief_sao_lidos_com_origem` dão `Ran 2 tests`, `OK`. O `forge-mutante` local recusou pela carga da máquina (load1/nproc 1.00 no teto 0.75); a morte de cada mutante das quatro specs fica provada pelos jobs `mutação (specs do diff)` do CI no head.
- O item do Entregar (E1.3055) bate com os commits `b2b0ea89`, `853266d4`, `1ff95b22` e `e590db9f`.

Afrouxamento real: não há. Nenhum mutante sai nem vira equivalente, e nenhuma guarda sai de spec. Cada lista de testes troca o nome que não resolvia (teste renomeado ou dividido) pelo que existe hoje, e duas listas ganham um teste: a guarda `arquivo_existe(achado)` em `impl-forge-check-a.json` e o filtro `TESTE_DO_DIFF` do `planejar` em `lote-m8-mapa.json`. Antes, o teste declarado não resolvia e o mutante não era conferido; agora é, e morre no CI.

## Parecer
Aprovado. A mudança faz o que o item pede: as specs apontam testes que existem e matam o mutante, e a `k164-mesma-base` fica para lote próprio, com as 4 linhas declaradas no fragmento.
