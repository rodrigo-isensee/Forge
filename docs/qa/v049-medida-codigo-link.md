---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-medida-codigo-link
commit: 01921fe26f4574c75e2e405d86536a3d595da80a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 medida-codigo-link (PR 1274, E1.682, revalidação E1.694)

- ci: 01921fe26f4574c75e2e405d86536a3d595da80a verde
- `gh pr checks 1274` no head 01921fe2 (run 47599414609): suíte partes 1 a 10, teto de pulados, instalação, verificações longas, passos e pareceres, todos `pass`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, como previsto.

## Revalidação da volta 1 (delta 14d47846..01921fe2, escopo incremental)
- A1 do parecer anterior: resolvido. `bin/forge-fechar:1883` (`modos=True`) agora tem o M11 (`tests/mutantes/v049-medida-codigo-link-2.json`), conferido à mão: o `de` bate com a linha, o `para` é `modos=False`, e o teste que deve cair é `Corte.test_marca_com_gitlink_sai_com_a_linha_de_teto`. O `--cobertura` segue dizendo "não coberto" em `bin/forge-fechar` por limite da ferramenta em arquivo shell.
- Linha mudada em `bin/forge-check` (`SEM_IGNORAR_SUBMODULO` no `--numstat` e no `--raw`): o M12 cobre o `--raw`; o `--numstat` é provado pelo mesmo teste, que exige `("-", GITLINK)` na contagem.
- `bin/forge-mutante tests/mutantes/v049-medida-codigo-link-2.json --base 14d4784659013526a4dc6fbc949d812848ffbb90`: `base=14d4784659013526a4dc6fbc949d812848ffbb90 mb=14d4784659013526a4dc6fbc949d812848ffbb90 rev=01921fe26f4574c75e2e405d86536a3d595da80a`; M9 morreu (tests/catraca.py:2244), M10 morreu (bin/forge-check:1317), M11 morreu (bin/forge-fechar:1883), M12 morreu (bin/forge-check:2767). Nenhum sobrevivente.
- Vermelho do teste novo do `.gitmodules` (`bin/forge-testes --vermelho b190a739d557fcd84cfdfa4c70da955e064283e9 --modulos test_forge_tamanho`, rc=0): `vermelho: base=b190a739d557 head=01921fe26f45`; `test_gitlink_com_ignore_all_no_gitmodules_recusa · H=ok · B=erro · prova (exceção)`. Na base o erro vem da API ausente (`modos`); a prova específica do `ignore = all` é o M12 morto.
- Vermelho do teste novo do fechamento (`--modulos test_fechar_corte`): `test_marca_com_gitlink_sai_com_a_linha_de_teto · H=ok · B=falha · prova (asserção)`; contagem: não prova=33; prova=1.

## Vermelho antes do verde da 1.ª rodada (ataque 1a8e1d5, base b190a739d557)
- `bin/forge-testes --vermelho b190a739d557fcd84cfdfa4c70da955e064283e9 --modulos test_forge_tamanho` (rc=0): `vermelho: base=b190a739d557 head=14d478465901`; 4 `prova (exceção)` (`test_git_que_nao_le_os_modos_recusa`, `test_gitlink_recusa_em_qualquer_pasta`, `test_link_de_bin_para_fora_da_lista_recusa`, `test_extensao_estranha_em_bin_e_scripts_conta_e_md_nao`) e 1 `prova (API ausente)` (`test_com_modos_marca_link_e_gitlink`); nenhum cai no head.
- `... --modulos test_catraca`: `tests.test_catraca.TamanhoNoTextoDoPr.test_link_de_bin_para_fora_da_lista_barra · H=ok · B=falha · prova (asserção)`; prova=1.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Atalho de `bin/` para fora da lista conta o teto mais um | `test_link_de_bin_para_fora_da_lista_recusa`, `test_link_de_bin_para_fora_da_lista_barra` | atalho para `docs/` (400 linhas atrás de 1) | passou |
| Extensão estranha em `bin/` e `scripts/` conta; `.md` fica fora | `test_extensao_estranha_em_bin_e_scripts_conta_e_md_nao` | `scripts/run.dat` 100, `bin/tool.txt` 60, `bin/LEIAME.md` 500 = 160 | passou |
| Gitlink conta em qualquer pasta | `test_gitlink_recusa_em_qualquer_pasta`, `test_com_modos_marca_link_e_gitlink` | `vendor/lib` (fora das pastas de código); atalho em `docs/*.md` fica fora | passou |
| `--raw` que falha recusa (falha fechada) | `test_git_que_nao_le_os_modos_recusa` | `--raw` com rc 1 | passou |
| Chamador `forge-fechar` mede com modos | `test_marca_com_gitlink_sai_com_a_linha_de_teto` (M11) | `modos=True` | passou, M11 morreu |
| `.gitmodules` do PR com `ignore = all` não esconde o gitlink | `test_gitlink_com_ignore_all_no_gitmodules_recusa` (M12) | gitlink `vendor/lib` sob `ignore = all` | passou, M12 morreu |

## Linhas de Histórico prontas
- E1.694 (qa-engineer): revalidação do QA do PR 1274 no delta 14d47846..01921fe2, aprovado: A1 resolvido (M11 morreu), M12 do `.gitmodules` morreu, vermelho do teste novo provado na base, CI do head verde. Parecer em docs/qa/v049-medida-codigo-link.md.
