---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-leitor-estrito
commit: af759e41004333c076d9fa89bf44e470334ce2ee
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049 (E1.3400), PR 1661, leitor estrito da sessão em curso (PR-1e1), volta 2

Escopo: só o delta `2ca664dc9..af759e410` fora dos pareceres (`bin/forge-check`, o teste, a spec de mutantes 7 e o fragmento). O resto do parecer anterior (E1.3386, em `2ca664dc9`, `git show 5cbfac0b8`) segue valendo.

- ci: af759e41004333c076d9fa89bf44e470334ce2ee verde
  Run 51139443359: suíte 1 a 10, verificações longas, passos, instalação, teto de pulados e as 7 specs de mutação verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Achados
- A1 (recomendado) tests/test_forge_check_sessao_em_curso.py:27 · nenhum teste liga o escritor do doutor ao leitor: `abertura` e cache são escritos à mão; se o formato do doutor mudar, a suíte segue verde e a prova vira sempre False. Segue da volta 1; cobrir no PR-1e2.

## Critério → teste → resultado
Só o que o delta muda; testes de `tests/test_forge_check_sessao_em_curso.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| V1.2a: `settings.json` falha fechado e sem comando excluído (S1, S3) | `Forjado.test_settings_sem_a_barreira` | ausente, false, null, 1; lista com item, null, texto | passou |
| V1.2a: `settings.local.json` não abre o sandbox (S2, S4) | `Forjado.test_settings_local_que_afrouxa` | false, null, lista com item | passou |
| V1.2e: `disableAllHooks` nos dois arquivos | `EmCurso.test_todos_os_hooks_desligados_no_settings`, `..._no_settings_local` | true, null, 1, 0, texto | passou |
| V1.2a: `settings.local.json` link quebrado | `Forjado.test_settings_local_link_ou_pasta` | cada leitura sozinha | passou |
| Legítimo segue True | `Legitimo.test_sessao_em_curso_provada`, `test_settings_local_que_nao_mexe_no_sandbox`, `test_settings_com_a_lista_de_excluidos_vazia_e_os_hooks_ligados` | lista vazia, `disableAllHooks: false` | passou |

## Perguntas da revalidação
- **Cada guarda nova tem teste que falha sem ela:** sim. Ver o vermelho e os mutantes abaixo.
- **Sondas S1 a S4 literais:** sim, as quatro formas do parecer de segurança da volta 1 estão nas tabelas, sobre o projeto legítimo, com o comentário de cada uma. S3 traz o `false` e a chave ausente.
- **Link quebrado (M11):** segue atacando a guarda antiga. Na prova inteira, a leitura nova do doutor recusaria o link antes e encobriria o mutante; o teste passou a chamar `sandbox_guarda_os_registros` e `registros_do_doutor` sozinhas, cada uma exigindo ValueError. A spec `-2`, que tem o M11, passou no CI.
- **Projeto legítimo:** segue True. Sonda com o modelo (`templates/projeto/.claude/settings.json`): com os dois registros no `denyWrite`, True; sem eles, False (o modelo espera o patch do dono, como antes). O legítimo do teste passou a trazer `failIfUnavailable: true`, que o modelo já tem.

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_check_sessao_em_curso`, com `TZ=XXX-14 FORGE_HOJE=2000-01-01 FORGE_VERIFICAR_VERSAO=0 LANG=C FORGE_VERSAO=9.9.9` no ambiente: `Ran 33 tests`, `OK`.
- Ficam para o PR-1e2, como diz o corpo do PR: a condição 2 (mesmo X.Y) e a configuração do usuário, que a prova não lê.

## Vermelho antes do verde
`bin/forge-testes --vermelho 2ca664dc94ad2d93b7424e765e2907428310df70 --modulos test_forge_check_sessao_em_curso` (o head `5cd128a0` é o `af759e41` mais o parecer de segurança):

```
vermelho: base=2ca664dc94ad head=5cd128a046ab módulos=test_forge_check_sessao_em_curso (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-versao-leitor-estrito.md, docs/qa/v049-versao-leitor-estrito.md, docs/reviews/v049-versao-leitor-estrito.md, docs/security/v049-versao-leitor-estrito.md
mantidos no HEAD: tests/mutantes/v049-versao-leitor-estrito-7.json, tests/test_forge_check_sessao_em_curso.py
tests.test_forge_check_sessao_em_curso.EmCurso.test_todos_os_hooks_desligados_no_settings · H=ok · B=falha · prova (asserção)
tests.test_forge_check_sessao_em_curso.EmCurso.test_todos_os_hooks_desligados_no_settings_local · H=ok · B=falha · prova (asserção)
tests.test_forge_check_sessao_em_curso.Forjado.test_settings_local_link_ou_pasta · H=ok · B=falha · prova (asserção)
tests.test_forge_check_sessao_em_curso.Forjado.test_settings_local_que_afrouxa · H=ok · B=falha · prova (asserção)
tests.test_forge_check_sessao_em_curso.Forjado.test_settings_sem_a_barreira · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=28; prova (asserção)=5
```

## Mutantes
- `bin/forge-mutante --cobertura --base 2ca664dc94ad2d93b7424e765e2907428310df70`, rc=0: `bin/forge-check:13680`, `:13689` e `:13705` saem `coberta` (M49 a M53 e M56; M54 e M55 mutam a lista de arquivos, em `:13704`).
- `bin/forge-mutante --conferir --base` (mesma base), rc=0: `conferidas: o trecho de cada spec do diff está no lugar`.
- Execução pelo CI (run 51139443359), sem rodada local: os 7 jobs `mutação (specs do diff)` verdes, 56 mutantes declarados (8 por spec).
