---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-apoio-copia-forge-check
commit: 3cfd35f9b0c8b012f40811e29ebe94e84aee1adf
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, apoio de cópia do forge-check nos testes (E900.968, PR 1988)

afrouxamento real: não. Nenhuma asserção, skip ou nome de teste mudou ou saiu, e `bin/` não mudou. Os testes trocados deixam de acusar, por acaso, uma importação nova no carregamento; os sete que copiam só o script seguem acusando (cenário CT-3).

- ci: 3cfd35f9b0c8b012f40811e29ebe94e84aee1adf verde

## Achados

- A1 (recomendado) tests/test_apoio_copia_forge_check.py:13 · Os sete testes que exigem a falta caem no primeiro módulo importado no carregamento: saem com 2 citando o módulo novo, não o esperado. O PR do movimento precisa levar os forge_check_*.py a essas cópias. A descrição do PR já declara.
- A2 (recomendado) tests/apoio_copia_forge_check.py:45 · A busca não acusa cópia com src=, com a lista em constante, por os.link ou em compreensão, nem olha subpastas de tests/. Nos 8 .py de subpastas não há cópia que ela reconheça; o PR só declara variável ou parâmetro.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Módulo novo na pasta e os testes trocados passam | CT-1, CT-2 | módulo importado no carregamento | passou na amostra |
| Os sete que exigem a falta seguem provando a falta | CT-3 | módulo na pasta, sem importação | passou; com importação no carregamento caem (A1) |
| Testes rodados e pulados iguais na develop e no head | CT-4 | 25 arquivos .py mudados | 0 saem, 5 entram (os novos); contagem do CI não lida |
| Nenhum controle fica mais fraco | CT-5 | asserção e skip no diff | passou |

## Cenários e resultado real

Plano montado sobre o critério da etapa; a entrega é só de teste, sem especificação de UX nem contrato.

- CT-1, módulo de brinquedo `bin/forge_check_brinquedo.py` importado no carregamento do `bin/forge-check` (só na cópia do QA, sem commit, desfeito depois). Amostra dos trocados, um comando por vez, todos OK: `test_atualizar_tolera_correcao`, `test_conferente_estavel` e `test_decisor` (34 testes); as classes `FerramentaDefasadaNoForge`, `CopiaDoCacheSemGit`, `FerramentaDefasadaNoProjeto` e `EscritaDoDestino` (39); `test_forge_testes_aviso_root`, `test_mapa_calculado` e `test_esperar_a_vez_unica` (35); `test_pre_push_leve` e `test_mutante_vez_na_pasta` (15). Os demais trocados não rodaram aqui.
- CT-2, `tests/test_apoio_copia_forge_check.py` no head: 5 testes, OK.
- CT-3, os sete que exigem a falta: com o módulo só na pasta, `Ran 7 tests ... OK`. Com a importação no carregamento, `Ran 7 tests ... FAILED (failures=16)`, contando subtestes; a mensagem cita `bin/forge_check_brinquedo.py ausente`.
- CT-4, contagem por AST nos 25 arquivos .py de `tests/` mudados: `base 1335 head 1340 saem 0 entram 5`, com os mesmos decoradores; nenhuma linha do diff acrescenta ou tira `skip` ou `exigir(`. Os totais de rodados e pulados em execução não foram lidos: estão no log e no artefato do CI, fora dos destinos liberados para este parecer. O check `teto de pulados` do head passou.
- CT-5, a busca do head aplicada aos testes da base `2f3d3289c`: `30 copias avulsas em 26 arquivos`, das quais 5 são as da lista `EXIGEM_A_FALTA`.

## Vermelho antes do verde

`bin/forge-testes --vermelho 2f3d3289cb98e86fbebd967fcffc38f9522e83d3 --modulos test_apoio_copia_forge_check` (rodada como root):

```
vermelho: base=2f3d3289cb98 head=3cfd35f9b0c8 módulos=test_apoio_copia_forge_check (restrito por --modulos)
revertidos à base: changelog.d/v052-apoio-copia-forge-check.md, tests/apoio_copia_forge_check.py, tests/apoio_versao_defasada.py
tests.test_apoio_copia_forge_check.CopiaAvulsa.test_copia_avulsa_nova_e_acusada · H=ok · B=erro · prova (API ausente)
tests.test_apoio_copia_forge_check.CopiaAvulsa.test_o_que_nao_copia_o_script_nao_e_acusado · H=ok · B=erro · prova (API ausente)
tests.test_apoio_copia_forge_check.CopiaAvulsa.test_so_quem_exige_a_falta_copia_a_mao · H=ok · B=erro · prova (API ausente)
tests.test_apoio_copia_forge_check.CopiarForgeCheck.test_modulo_novo_na_pasta_vai_junto · H=ok · B=erro · prova (API ausente)
tests.test_apoio_copia_forge_check.CopiarForgeCheck.test_sem_origem_copia_os_de_bin · H=ok · B=erro · prova (API ausente)
contagem: prova (API ausente)=5
```

## Mutação

Não rodada à mão, por ordem do brief (máquina carregada). No CI do head, os dois jobs `mutação (specs do diff)` passaram, um por arquivo de `tests/mutantes/` deste pedido.
