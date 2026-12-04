---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c3-autor-status
commit: 0827188d7f7467f5aaecfdb448057b57c8463e8b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 · PR 1170, o status do autor do código só vale com o parecer conferido (G2 C3, M9.3, E1.121)

Sou uma instância diferente da autora (E1.99). Esta é a 1.ª rodada, no head 0827188d, com Base-sha 37d3e976. O QA e a segurança revisam o mesmo head em paralelo.

## Escopo lido
- Diff `37d3e976..0827188d`, 2 commits: `bin/forge-check` (+21: a guarda em `publicado_no_pr` e a função `status_do_conferido`), `tests/test_forge_pareceres.py` (+64: o ajudante `autoria`, 4 testes novos e 4 testes antigos ajustados), a spec `tests/mutantes/v049-g2-c3-autor-status.json` (C3-M1 a M7) e o fragmento `changelog.d/`.
- Tamanho (H1): 21 linhas de código, um comportamento só.

## Checklist
1. **Faz o pedido.** Quando o papel do tipo está entre os `Agente destino` dos briefs de código selados da branch (`autores_da_volta`, a mesma leitura do E50.6), o status só vale se o sha256 da descrição for o do texto normalizado de um arquivo da pasta do tipo no último `parecer conferido` do Histórico (`ultimos_do_historico`). Sem pedido, ou com pedido sem autor lido (selo que não confere), só o conferido vale: falha fechada. O `parecer agregar` herda pelo mesmo `publicado_no_pr` e fica `pending` (`test_c11_autor_do_codigo_fica_pending`).
2. **Retirada da checagem da `branch:` do conferido.** Ela não está no diff, e a docstring diz que a branch vem no texto. Conferi a afirmação: `bin/forge_pareceres.py:202` recusa o status cujo texto tem `commit`, `branch`, `pedido`, `tipo` ou veredito diferentes do status (M8.1), e o `forge_pareceres.py:199` amarra o sha256 da descrição ao corpo do comentário. Se o sha256 do conferido é igual ao da descrição, o texto conferido é o mesmo, com a mesma `branch:`. Uma segunda checagem seria redundante, e um mutante nela não morreria. Retirá-la não afrouxa nada.
3. **Testes antigos com brief de papel não autor.** São 4: `test_pr_da_lista_com_status_aprovado_e_dominio_intacto_passa`, `test_forge_check_pr_le_o_status`, `test_aprovado_vigente_grava_success_e_imprime_as_linhas` e `test_m13_1_exigido_sem_status_fica_pending`. Antes, eles não montavam pedido. Com a falha fechada, ficariam sem autor lido e o status deixaria de valer. Agora montam `autoria(self, "forge:dev")`, que é o caminho legítimo do review por papel não autor. As asserções não mudaram, então o ajuste não esconde regressão: o que eles provavam continua provado, sob a regra nova.
4. **Legibilidade e erros.** A função é curta, a docstring cita M9.3, E50.6 e M8.1, e a mensagem de recusa nomeia a saída (o `parecer conferido`). Num P que apaga o arquivo, o `cat-file` falha e o hash fica o do texto vazio, que nenhuma descrição aprovada tem. O P ilegível fica fora de `ultimos` e também falha fechado.
5. **Segurança.** O parecer é do `security-engineer`, no mesmo head.
7. **Testes e mutantes.** São 4 testes de comportamento (gh falso, repositório real). Cobrem: o autor sem conferido reprova, com conferido passa e o não autor passa; conferido com outro texto ou de outra pasta não vale; sem pedido e com selo adulterado, falha fechada, e o conferido passa mesmo sem autor lido; o agregado fica `pending`. Há um mutante por guarda, 7 no total, todos mortos.
9. **Commits.** São 2 commits coerentes, em Conventional Commits em português. O título só aperta, sem `afrouxa-regra`, o que está correto.
10–13. Não há ADR, mecanismo novo nem flag. Nenhum trecho de `invariantes` foi tocado.

## Verificação
- ci: 0827188d7f7467f5aaecfdb448057b57c8463e8b verde
- Pelo `gh pr checks 1170` no head 0827188d, passaram: suíte 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, catraca (conferência), bateria (pareceres) e árvore já provada. Os jobs "push na develop" ficaram em skipped, como devem no PR. `bateria (espera parecer)` e `catraca (espera rótulo)` estão pendentes à espera do parecer e do rótulo, como o G3 prevê.
- `python3 -m unittest tests.test_forge_pareceres -k c11 -k forge_check_pr_le_o_status -k aprovado_vigente -k m13_1 -k pr_da_lista`: 11 testes, OK.
- `bin/forge-mutante tests/mutantes/v049-g2-c3-autor-status.json`, com carga abaixo de 8, no rev 0827188d7f74: C3-M1 a C3-M7 morreram.

## Achados
- A1 (recomendado) bin/forge-check:2370 · o problema de `pedido_da_conferencia` (briefs com dois pedidos, pedido ilegível) é descartado em `_`; a recusa sai como "autor ou autores não se leem" sem dizer por quê. Falha fechada, mas o motivo ajudaria quem lê o `pr`.

## Parecer
Aprovado. A guarda faz o que o M9.3 pede, falha fechada onde não lê o autor, e os 7 mutantes morrem. A retirada da checagem da `branch:` é coberta pelo M8.1 via sha256. Os testes antigos ajustados só passaram a montar o caminho legítimo, sem mudar as asserções. A1 é recomendado: vira cartão depois do merge.
