---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-lista-da-main
commit: bad5e9df7048c42278b947ecaf5f7fb967b84d15
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 (melhoria/v048-rotulo-lista-da-main, PR 1123, E14.1288)

Revalidação da volta 1, no head bad5e9df, só o delta de `forge-check parecer delta` (fbb3cb8f..bad5e9df): `bin/forge-fechar`, `tests/catraca.py`, `tests/test_catraca.py`, `tests/test_fechar_corte.py`, `tests/apoio_volta_unica.py`, as specs `-4`, `-5`, `-6` e a `v048-rotulo-lista-da-main.json`, o changelog e o teto do corpus. A 1.ª rodada (fbb3cb8f, 11 critérios, 18 mutantes) fica de pé para o que o delta não tocou.

- ci: bad5e9df7048c42278b947ecaf5f7fb967b84d15 verde

`gh pr checks 1123` no sha revisado (run 46825234151): suíte 1 a 10 de 10, python 3.14, instalação, teto de pulados, verificações longas, passos, árvore já provada, `bateria (espera parecer)`, `bateria (pareceres)`, `catraca (conferência)` e `catraca (espera rótulo)`, todos `pass`; nenhum pendente nem falho (os `skipping` são jobs de push na develop).

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linha de item dentro de comentário HTML não conta | `ListaDaMain.test_linha_dentro_de_comentario_nao_conta` | corpo com a linha só dentro de `<!-- -->` | passou; vermelho na base |
| Rotulado sem `#n` no assunto entra pela API | `ListaDaMain.test_rotulado_sem_numero_no_assunto_entra_pela_api` | PR rotulado que só a API devolve | passou; vermelho na base |
| Fonte GitHub: rotulados e issue | `ListaDaMain.test_fonte_github_rotulados_e_issue` | `#n` de issue fora; rotulados lidos pela API | passou; vermelho na base (API ausente) |
| Vale o rótulo presente no merge | `ListaDaMain.test_vale_o_rotulo_presente_no_merge` | rótulo tirado depois do merge | passou; vermelho na base |
| Título com comentário aberto esconde e barra | `ListaDaMain.test_titulo_com_comentario_aberto_esconde_e_barra` | `<!--` sem fecho esconde o resto | passou; vermelho na base |
| Número de issue sai com mensagem | `ListaDaMain.test_numero_de_issue_sai_com_mensagem` | `#n` que não é PR, aviso explícito | passou; vermelho na base |
| `forge-fechar` não escreve motivo com `<`, `>` ou crase | `Corte.test_lista_da_main_traz_motivo_e_pedido_de_cada_item` | motivo com `<!--` vira linha "preencha à mão" | passou; vermelho na base |
| `TamanhoNoTextoDoPr` segue verde | classe inteira | n/a | passou |
| `ListaDaMain` segue verde | classe inteira (inclui `test_leitura_que_falha_barra`) | n/a | passou |

## Cenários e resultado real
- Local, no head (cópia própria, `cd tests`): `python3 -m unittest test_catraca.ListaDaMain test_catraca.TamanhoNoTextoDoPr test_catraca.FonteDoGithub test_catraca.RotuladosDaLeva test_fechar_corte` → `Ran 71 tests in 66.870s` · `OK`.
- Vermelho antes do verde, `bin/forge-testes --vermelho fbb3cb8fa8dc2a0882bf4ad57a5a099ce3528e69 --modulos test_catraca,test_fechar_corte --prazo 1500` (saída 0; abre com `vermelho: 2 módulos em duas cópias, em série; prazo de 1500 s por módulo e cópia`; o prazo largo evita o "sem veredito" da 1.ª rodada). A base do vermelho é o head da 1.ª rodada; o que cai na base é só o teste do delta:
  - `ListaDaMain.test_fonte_github_rotulados_e_issue · H=ok · B=erro · prova (API ausente)`
  - `ListaDaMain.test_leitura_que_falha_barra · H=ok · B=falha · prova (asserção)`
  - `ListaDaMain.test_linha_dentro_de_comentario_nao_conta · H=ok · B=falha · prova (asserção)`
  - `ListaDaMain.test_numero_de_issue_sai_com_mensagem · H=ok · B=falha · prova (asserção)`
  - `ListaDaMain.test_rotulado_sem_numero_no_assunto_entra_pela_api · H=ok · B=falha · prova (asserção)`
  - `ListaDaMain.test_titulo_com_comentario_aberto_esconde_e_barra · H=ok · B=falha · prova (asserção)`
  - `ListaDaMain.test_vale_o_rotulo_presente_no_merge · H=ok · B=falha · prova (asserção)`
  - `Corte.test_lista_da_main_traz_motivo_e_pedido_de_cada_item · H=ok · B=falha · prova (asserção)`
  - `contagem: não prova (passa na base)=524; prova (API ausente)=1; prova (asserção)=7`
- Mutantes do delta: `bin/forge-mutante tests/mutantes/v048-rotulo-lista-da-main.json tests/mutantes/v048-rotulo-lista-da-main-4.json tests/mutantes/v048-rotulo-lista-da-main-5.json tests/mutantes/v048-rotulo-lista-da-main-6.json --processos 2` → saída 0, 25 de 25 `morreu`, nenhum sobrevivente, nenhum sem veredito: M1 a M8 (inclui os reescritos M3, M4, M6, M7, M8: `catraca.py:1924`, `1925`, `1959`, `1967`, `1969`), M20 a M27, M28 a M34 (M34 em `bin/forge-fechar:1812`) e M35, M36. As specs `-2` e `-3` (M9 a M19) não mudaram no delta e não foram rerrodadas.
- Cobertura (`bin/forge-mutante --cobertura --base 89858b87`): toda condição Python mudada sai `coberta` ou `isenta` com equivalente justificado; a única pendência listada é `não coberto: bin/forge-fechar`, arquivo shell que a checagem não lê; a guarda nova dele (`case $motivo in *[\<\>\`]*`) tem o M34, morto.
- Permissões e acessibilidade: n/a (ferramenta de linha de comando, sem UI).
