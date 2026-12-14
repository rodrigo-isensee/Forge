---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-matriz
commit: 932c73c3cbd5c6fcd28becd58130f4a19303d023
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1793, PR 1433, revalidação depois da volta E1.1787)

Classe C (`.github/workflows/diario.yml` protegido pela catraca). Head do PR conferido por `gh pr view 1433 --json headRefOid`: 932c73c3, sem commit depois dele.

- ci: 932c73c3cbd5c6fcd28becd58130f4a19303d023 verde

## Delta lido
`forge-check parecer delta docs/reviews/v049-diario-mutantes-matriz.md`, intervalo 9bf5dc2c..932c73c3 (commits 3c67093e, 3717f5f4 e 932c73c3 depois do parecer a988dc5b): `.github/workflows/diario.yml`, `tests/mutantes/v049-diario-mutantes-matriz.json`, `tests/test_diario_mutantes_matriz.py` e `tests/test_suite_partes.py`. Nada fora do delta foi relido.

## Parecer
Aprovado. O código do delta tem 6 linhas no `diario.yml`: agora `PARTE` precisa ser exatamente `"1"`, `"2"` ou `"3"`. Se vier ausente ou fora disso, `sys.exit(<texto>)` sai com 1 e não grava nada em stdout, e o `bash -e` do passo aborta antes de rodar qualquer mutante. Antes, nesses casos a fatia saía vazia e o job ficava verde. O comportamento é um só e cabe no teto H1.

Testes. `test_parte_ausente_ou_fora_de_1_a_3_e_recusada_com_saida_1` roda o Python do passo de verdade, com ambiente limpo e `-I`, para 8 valores ruins (ausente, vazio, 0, 4, -1, 1.0, " 1", um) e para os 3 bons. `test_f6_diario_mutante_vivo_reprova_o_job_e_so_ele` confere que o passo inteiro sai com 1 quando falta a `PARTE`. O conserto do ambiente no `FiacaoDoCI` (agora `PARTE=1` fixa, e não a variável retirada) acompanha a nova recusa, e o comentário ficou coerente com ela. O teste da união (A1 do parecer anterior) roda numa árvore descartável de 95 specs, com uma delas toda pendente. Para cada dia do ciclo de 30, ele compara a união das 3 partes com a fatia calculada sem a divisão, confere que as partes são disjuntas e, no dia 6, que nenhuma parte fica vazia. Isso resolve o A1. O `fail-fast: false` agora é afirmado no `strategy:` do job.

Mutantes. Os novos M8 a M12 cobrem uma linha de guarda cada um: fail-fast, a recusa, o conjunto de 3, a saída 1 e o `% 3`. O `bin/forge-mutante` no sandbox recusa por carga fixa 1.00 (conserto em curso). Essa recusa não conta como reprovação. Vale o log do Controlador, rodado fora do sandbox em 932c73c3 (`/tmp/claude-0/forge-mutantes-v049-melhoria-v049-diario-mutantes-matriz-devops-engineer.log`): 12 de 12 mortos, rc=0. Pronto do autor pelo Controlador (`/tmp/claude-0/forge-pronto-v049-melhoria-v049-diario-mutantes-matriz-devops-engineer.log`): 2800 testes, rc=0 no 3.14. O 3.12 vale pelo CI.

Provas lidas: `gh pr checks 1433` com o head 932c73c3 verde em todos os checks concluídos (suíte 3.12 nas 10 partes, instalação e bateria 3.14, catraca de conferência), fora `bateria` e `catraca`, que esperam o parecer e o rótulo. Rodei os testes que o diff toca, `tests.test_diario_mutantes_matriz` e `tests.test_suite_partes.FiacaoDoCI` com `PARTE=2` no ambiente: 24 testes OK.
