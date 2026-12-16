---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-fala-com-caminho
commit: 5df68dbf7e2f2a365009ec4c64b57f72ebf5191d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 decisao-fala-com-caminho (PR 1566, E1.2593), volta 1

- ci: 5df68dbf7e2f2a365009ec4c64b57f72ebf5191d verde

Este parecer substitui o reprovado de `commit: 6d02e10c`. Escopo: só o delta 6d02e10c..5df68dbf (`forge-check parecer delta`): `FALA_CITADA` com `[0-9]`, `fala_existe` e o marcador `(ausente)` em `decisoes_cobradas`, o teste novo e a sonda S1, as duas specs de mutantes, o changelog. `gh pr checks 1566` no head: tudo verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam este parecer e o rótulo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do parecer anterior: só dígito ASCII | `test_fala_fora_do_nome_do_gravador_reprova` (sonda S1: dígito de largura total) | dígito Unicode, `fala-1.md`, `nota-...`, pasta `..` | passou; cai na base 6d02e10c |
| Fala citada pelo caminho é informativa, sem `(ausente)` quando o arquivo existe | `test_fala_citada_pelo_caminho_nao_reprova`, `test_citacao_que_o_gravador_imprime_passa_na_conferencia` | as duas formas do prefixo; forma que o gravador imprime | passou |
| Fala inexistente sai `(ausente)`, sem ler e sem reprovar | `test_fala_citada_inexistente_sai_ausente_sem_reprovar` | ausente, pasta no lugar do arquivo, symlink para fora de `docs/pedidos/` | passou; cai na base nos 3 subcasos |

## Provas
- `python3 -m unittest tests.test_forge.DecisoesCobradas tests.test_forge.AntiDuplicacao`: 36 testes OK no head.
- Vermelho (cópia descartável em $TMPDIR, só `bin/forge-check` voltado a 6d02e10c): `FAILED (failures=4)`: `test_fala_citada_inexistente_sai_ausente_sem_reprovar` nos 3 subcasos (`ausente`, `pasta`, `aponta para fora`) e `test_fala_fora_do_nome_do_gravador_reprova` no subcaso de largura total. No head, OK.
- Sonda direta: `re.fullmatch` do padrão novo com `fala-` de dígitos de largura total: `False`.
- Mutantes declarados (`tests/mutantes/v049-decisao-fala-com-caminho.json` e `-2.json`): a máquina estava acima do teto (`forge-mutante`: "load1/nproc 1.00 no teto 0.75", nada executado), então valem os jobs do CI no head: `mutação (specs do diff) (...fala-com-caminho.json)` pass, `mutação (specs do diff) (...fala-com-caminho-2.json)` pass e `mutação (lista das specs)` pass. Conferência da lista contra o diff: um desfaz o `[0-9]` (volta o `\d`); dois cobrem os dois operandos de `real is not None and real.is_file()`; dois cobrem as duas faixas do `(ausente)`. Cada linha de guarda mudada tem mutante.
- `fala_existe` só chama `is_file()` sobre o resultado de `dentro_da_raiz`: não lê o arquivo, e caminho fora da raiz ou pasta não conta como fala.
- Sem teste pulado; sem banco nem navegador; sem janela de carga (não é velocidade nem E2E).

## Bug anterior
`docs/qa/bugs/v049-fala-citada-digito-unicode.md` fica no diff como registro meu, estado corrigido em 5df68dbf (severidade média, sem bug aberto).
