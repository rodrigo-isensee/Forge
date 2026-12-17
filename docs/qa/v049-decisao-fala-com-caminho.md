---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-fala-com-caminho
commit: b936b80a475996921ef019e633dcbc5e426dfcdd
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 decisao-fala-com-caminho (PR 1566, E1.2605), volta 2

- ci: b936b80a475996921ef019e633dcbc5e426dfcdd verde

Este parecer substitui o aprovado de `commit: 5df68dbf`, que o publicar recusou. Escopo: só o delta 5df68dbf..b936b80a (`forge-check parecer delta`): `fala_existe` passa a usar `arquivo_existe` (A3 da segurança), o teste do nome de pasta acima de 255, a spec de mutantes (um mutante novo e o ajuste dos dois que citavam a linha), o changelog. `gh pr checks 1566` no head b936b80a: tudo verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A3 da segurança: nome longo demais não propaga OSError, sai `(ausente)` | `test_fala_com_nome_de_pasta_longo_sai_ausente_sem_traceback` | nome de pasta de 300 caracteres (acima do limite de 255 do sistema); rc 0, sem `Traceback`, linha `(ausente)` | passou; cai com o código de 5df68dbf |
| Fala existente continua informativa, sem `(ausente)` | `test_fala_citada_pelo_caminho_nao_reprova`, `test_citacao_que_o_gravador_imprime_passa_na_conferencia` | as duas formas do prefixo; forma que o gravador imprime | passou |
| Fala inexistente, pasta no lugar, symlink para fora: `(ausente)` sem reprovar | `test_fala_citada_inexistente_sai_ausente_sem_reprovar` | ausente, pasta, symlink | passou |
| Recusa de registro ausente não afrouxa | `test_fala_fora_do_nome_do_gravador_reprova` | dígito Unicode, `fala-1.md`, `nota-...`, pasta `..` | passou |

## Provas
- `python3 -m unittest tests.test_forge.DecisoesCobradas tests.test_forge.AntiDuplicacao` no head: 37 testes, OK.
- Vermelho (cópia descartável em $TMPDIR, só `bin/forge-check` voltado ao de 5df68dbf): `test_fala_com_nome_de_pasta_longo_sai_ausente_sem_traceback` dá `FAILED (errors=1)` com `OSError: [Errno 36] File name too long` vindo do `is_file`. No head, OK. O teste ainda força o comportamento do 3.12 por mock de `Path.is_file`, então vale também no 3.13+, que já engole o erro.
- Mutantes declarados (`tests/mutantes/v049-decisao-fala-com-caminho.json` e `-2.json`): rodam pelo CI do head, que é a prova da mutação grande: `mutação (specs do diff) (...fala-com-caminho.json)` pass, `mutação (specs do diff) (...fala-com-caminho-2.json)` pass, `mutação (lista das specs)` pass. Conferência da lista contra o diff: a única linha de guarda mudada (`fala_existe`) tem o mutante que a devolve a `is_file` (morre pelo teste do nome longo) e os dois que tiram cada operando; os ajustes de `de` nos outros mutantes só acompanham o texto novo da linha.
- Suíte no CI do head: as 10 partes em python 3.12, python 3.14, instalação, teto de pulados e verificações longas, todas pass.
- Sem teste pulado; sem banco nem navegador; sem janela de carga (não é velocidade nem E2E).

## Bug anterior
O registro `docs/qa/bugs/v049-fala-citada-digito-unicode.md` fica como está (corrigido em 5df68dbf, sem bug aberto); este commit não o toca.
