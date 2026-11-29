---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-f5-tamanho-hook
commit: 6782dcb196911c524900f498fcdbdedb26872d57
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 E14.547, PR #1035 (F5 tamanho pela ferramenta, parte do hook), 1ª rodada

- ci: 6782dcb196911c524900f498fcdbdedb26872d57 falhou (3 testes em 2 partes da suíte; veja o achado A1)

Escopo: `7c7c6929...6782dcb1` (`hooks/parecer.py`, `tests/test_hook_parecer_tamanho.py`, 13 fixtures, duas specs de mutantes). Sem especificação de UX nem `CA-n`: a obrigação é o pedido de E14.531 (ordem do dono de 26/11, F5-TAMANHO-PELA-FERRAMENTA) e a regra `R-REVIEW`.

## Achados
- A1 (bloqueante) tests/apoio_volta_unica.py:120 · o CI do head falha na suíte (partes 1/5 e 4/5): test_hooks_volta_corpus (4723 subprocessos, teto 4631) e dois de test_testes_tocados (FORGE_CHECK sem test_hook_parecer_tamanho, tests/testes_tocados.py:162). Reproduzidos local. O autor atualiza o mapa e recalibra o teto, com o motivo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| gh pr create para develop acima de 150 linhas recusa (normal, `--draft`, sem `--base`) | fixtures tamanho-normal-151, rascunho-151, sem-base-151 | 151 recusa, 150 libera (rascunho-150) | passou |
| base não develop não conta | tamanho-base-homolog-151-libera | base homolog | passou |
| exceção `teto: excedido` só via `--body-file`/`-F` literal | tamanho-body-file-excecao, f-excecao | caminho literal | passou |
| corpo por texto, stdin, link, fora da cópia e `n` menor recusam | tamanho-body-texto, stdin, link, fora-da-copia, n-menor | stdin, symlink, fora da cópia | passou |
| arquivo comum até 64 KiB; pasta e FIFO não | CorpoDoArquivo.test_no_teto_le_e_acima_nao, test_pasta_e_fifo | 64 KiB e 64 KiB+1 | passou |
| develop ou head ausente recusa | tamanho-head-ausente, TamanhoNaAbertura.test_sem_develop_recusa | ausência | passou |
| regressão do hook de parecer | test_hooks_parecer_repo, _matriz | n/a | passou |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho 7c7c6929d5bf9cf1f63b97a172a00d155081a1d1 --modulos test_hook_parecer_tamanho` saiu 0: `vermelho: base=7c7c6929d5bf head=6782dcb19691`; revertidos à base `hooks/parecer.py`, o fragmento e `docs/hooks-fixtures.md`; `contagem: prova (API ausente)=6; prova (asserção)=1`.
- Afetados: `test_hook_parecer_tamanho`, `test_hooks_parecer_repo`, `test_hooks_parecer_matriz`: 21 testes, OK.
- Mutantes: `bin/forge-mutante --processos 2 tests/mutantes/v048-f5-tamanho-hook.json tests/mutantes/v048-f5-tamanho-hook-2.json` saiu 0, M1 a M14 `morreu` (M10 com `(erro)`: o teste declarado erra sob o mutante e passa sem ele).
- Cobertura: `bin/forge-mutante --cobertura --base 7c7c6929...` listou 13 linhas de guarda, todas `coberta`; nenhuma sem mutante.
- CI: a run do head 6782dcb falhou na suíte (partes 1/5 e 4/5; `bateria` falha por consequência). Falhas lidas nas anotações dos check-runs e reproduzidas local: `test_hooks_volta_corpus.test_corpus_nos_dois_hooks` (4723 subprocessos contra teto 4631; interpretador 6151803 contra 6094490), `test_testes_tocados.MapaDoForgeCheck.test_mapa_lista_todo_modulo_que_usa_o_forge_check` e `CaminhoFiltroEAviso.test_test_hooks_pelo_caminho_roda_quem_reaproveita_o_lote_dele`. O autor rodou só os módulos próprios. O head atual (010a3fc, só pareceres) tem CI novo em curso, sem relação com o defeito.
- Bugs: sem arquivo em `docs/qa/bugs/`; o A1 cobre (severidade alta, bloqueia o merge).
