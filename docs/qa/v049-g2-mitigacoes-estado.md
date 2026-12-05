---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-mitigacoes-estado
commit: 952b4122bbe3d41f3858c9d91163be44dd540fcc
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 G2-MITIGACOES-ESTADO (PR 1222, E1.472)

- ci: 952b4122bbe3d41f3858c9d91163be44dd540fcc verde
- detalhe: `gh run list` do head 952b4122 e do e00642f3: CI, Catraca e Obsoletas com sucesso nos dois; no PR, só `bateria (espera parecer)` pendente, que espera os pareceres.

Escopo: só documentação (diff `181afe19..952b4122`: seção 10 nova de `docs/security/ameacas/g2-parecer-status.md`, linha de estado na seção 9, 3 marcadores trocados, fragmento `changelog.d/v049-g2-mitigacoes-estado.md`). Sem código: vermelho antes do verde e mutação não se aplicam. A obrigação aqui é a de fonte: cada mitigação dada como feita tem de ter prova na `develop`, e nenhuma afirmação fica sem fonte.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os PRs citados como feitos estão na `develop` | `git merge-base --is-ancestor` de 55810d1c (#1161), 4193061f (#1170), 32df55bf (#1202), 9fe4a1a1 (#1205) em `origin/develop`; #1175 (e8c3cde8) no `git log origin/develop` | só o merge vale, PR aberto não | passou |
| M4.1 feita (parte do G2) | `REGISTRO` em `bin/forge_pareceres.py:22`, lido em `:87`, gravado em `:107`, com `O_NOFOLLOW`; `test_c5_registro_forjado_com_status_sem_comentario_integro_recusa` (`tests/test_forge_pareceres.py:436`) | registro forjado | passou (nome e linha conferidos; o teste rodou OK) |
| M9.2 feita | `test_autoria_jsonl_trava_na_sessao_do_forge` (`tests/test_conformidade_pareceres.py:397`), `..._ancestral_como_destino` (`:301`), `..._acima_da_raiz` (`:321`), `..._link_com_o_registro` (`:432`) | destino ancestral, acima da raiz, link | passou (rodaram OK) |
| M9.3 feita | `test_c11_autor_do_codigo_publica_review_nao_vale` (`tests/test_forge_pareceres.py:1048`), `test_c11_conferido_com_outro_texto_ou_pasta_nao_vale` (`:1058`), `test_c11_sem_autores_legiveis_falha_fechada` (`:1065`), `test_c11_autor_do_codigo_fica_pending` (`:1480`) | sem autores legíveis: falha fechada | passou (rodaram OK) |
| M18.1 feita (A1 e A2) | `REMOTO` sem `http://` (`bin/forge_pareceres.py:18`); `test_c23_sem_origin_ou_origin_fora_das_formas` (`tests/test_forge_pareceres.py:298`), `test_c23_post_vai_ao_repositorio_do_origin` (`:308`) | remoto `http://`, `GH_REPO` noutro repositório | passou (rodaram OK) |
| M10.1 [B] por desenho | `publicar_pela_copia` (`hooks/conformidade.py:3035`), `pareceres_pela_copia` (`:3049`); `test_c12_publicar_pela_copia_barrado` (`tests/test_conformidade_pareceres.py:271`), `test_c12_modulo_da_copia_barrado` (`:471`) | execução pela cópia da branch | passou (rodaram OK) |
| M4.2 aberta, opcional | `GRAVA_PARECER_POR_API` (`hooks/conformidade.py:188`); `test_c21_gh_api_statuses_barrado` (`:205`), `test_c21_gh_pr_comment_com_marcador_barrado` (`:219`), `test_c21_graphql_de_comentario_barrado` (`:366`), `test_c21_endpoint_ilegivel_barrado` (`:383`); `test_c21_status_pelo_python_nao_vale_na_leitura` (`tests/test_forge_pareceres.py:443`); `hooks/conformidade.py` em `PROTEGIDOS` (`tests/catraca.py:49`) | linha fora do modelo do hook | passou (rodaram OK) |
| M10.2 aberta, dormente | `lista_fechada` lê o ref local sem rede (`bin/forge_pareceres.py:341` e `:348`); `.github/pareceres-lista-fechada.json` não existe na árvore | sem rede, sem o arquivo | passou (conferido na leitura do código e do arquivo ausente) |
| Seção 10.1 (o que segura o G2.2) | M10.2 e M20.2 seguem abertos (sem o arquivo da lista fechada); #1216 e #1209 conferidos abertos no `gh pr view` | n/a | passou |
| 3 marcadores trocados e fragmento | diff da seção 2 (T9), da seção 3 (M9.3, M9.2) e do fragmento; `forge-check docs --base develop` | n/a | passou (`docs: ok`, rc=0) |

## Cenários e resultado real
- CT-01 testes de ligação citados: `python3 -m unittest tests.test_forge_pareceres tests.test_conformidade_pareceres -k <nomes citados>`: `Ran 24 tests ... OK` (a seção diz 10 testes de ligação; rodei todos os nomes que ela cita, e passam).
- CT-02 nomes e linhas: todos os `def` citados existem nas linhas dadas (`grep -n`); as linhas de `bin/forge_pareceres.py`, `hooks/conformidade.py` e `tests/catraca.py` batem.
- CT-03 `develop` andou depois do `181afe19` (tip `10e0d15f`): a base do PR é ancestral dela; a seção diz "conferido na `develop` 181afe19", e a afirmação vale para esse sha.
- Neutralidade: o parecer não cita nome de agente de stack nem termo de `tests/config.json`.

Sem bug aberto. Nada a reportar como achado.
