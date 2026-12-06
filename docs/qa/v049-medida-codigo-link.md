---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-medida-codigo-link
commit: 14d4784659013526a4dc6fbc949d812848ffbb90
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 medida-codigo-link (PR 1274, E1.682)

- ci: 14d4784659013526a4dc6fbc949d812848ffbb90 verde
- Run do head: 47594920677 (`gh pr checks 1274`): suíte partes 1 a 10, teto de pulados, instalação, verificações longas, passos e pareceres, todos `pass`. O run seguinte (47597447880, sha e32cc32d, só `docs/reviews/` e `docs/security/`) não conta como prova do head.

## Achados
- A1 (bloqueante) bin/forge-fechar:1 · MEDIDA-DE-CODIGO-ESCAPA: a única linha mudada em `bin/forge-fechar` (`modos=True`) não tem mutante em nenhuma spec; `forge-mutante --cobertura --base b190a739` imprime `não coberto: bin/forge-fechar`. Sem ele, tirar o argumento deixa o fechamento cego a atalho e gitlink e nada cai.

## Vermelho antes do verde (ataque 1a8e1d5, base b190a739d557)
- `bin/forge-testes --vermelho b190a739d557fcd84cfdfa4c70da955e064283e9 --modulos test_forge_tamanho` (rc=0): `vermelho: base=b190a739d557 head=14d478465901`; 4 `prova (exceção)` (`test_git_que_nao_le_os_modos_recusa`, `test_gitlink_recusa_em_qualquer_pasta`, `test_link_de_bin_para_fora_da_lista_recusa`, `test_extensao_estranha_em_bin_e_scripts_conta_e_md_nao`) e 1 `prova (API ausente)` (`test_com_modos_marca_link_e_gitlink`); contagem: não prova=43; nenhum cai no head.
- `... --modulos test_catraca`: `tests.test_catraca.TamanhoNoTextoDoPr.test_link_de_bin_para_fora_da_lista_barra · H=ok · B=falha · prova (asserção)`; contagem: não prova=520; prova=1.
- Total: 5 erros e 1 falha na base, verde no head, como o pedido anunciava.

## Cobertura dos mutantes
`bin/forge-mutante --cobertura --base b190a739d557fcd84cfdfa4c70da955e064283e9`: `forge_tamanho.py:33` (M1), `:35` (M2), `:42` (M3, M4, M5), `:51` (M6); `forge-check:2761` (M7), `:2764` (M8), `:1317` (M10, spec -2); `não coberto: bin/forge-fechar` (A1). Os 10 mutantes declarados não foram rodados aqui (mutação no CI, por ordem do brief); as 4 specs antigas editadas aparecem como `spec editada`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Atalho de `bin/` para fora da lista conta o teto mais um | `test_link_de_bin_para_fora_da_lista_recusa`, `test_link_de_bin_para_fora_da_lista_barra` | atalho para `docs/` (400 linhas atrás de 1) | passou |
| Extensão estranha em `bin/` e `scripts/` conta; `.md` fica fora | `test_extensao_estranha_em_bin_e_scripts_conta_e_md_nao` | `scripts/run.dat` 100, `bin/tool.txt` 60, `bin/LEIAME.md` 500 = 160 | passou |
| Gitlink conta em qualquer pasta | `test_gitlink_recusa_em_qualquer_pasta`, `test_com_modos_marca_link_e_gitlink` | `vendor/lib` (fora das pastas de código); atalho em `docs/*.md` fica fora | passou |
| `--raw` que falha recusa (falha fechada) | `test_git_que_nao_le_os_modos_recusa` | `--raw` com rc 1 | passou |
| Chamador `forge-fechar` mede com modos | nenhum mutante | `modos=True` | sem prova (A1) |

## Fora do que provei
O `.gitmodules` com `ignore = all` (A1 do parecer de segurança) é do domínio dele; não o reproduzi.

## Linhas de Histórico prontas
- E1.682 (qa-engineer): QA do PR 1274 no head 14d47846, reprovado: vermelho 5 erros e 1 falha na base provado e verde no head, bordas cobertas; 1 bloqueante (forge-fechar sem mutante). Parecer em docs/qa/v049-medida-codigo-link.md.
