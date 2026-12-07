---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-porcelain
commit: 72f319c287ffd548588e91eefe35f78e119c746d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049 (PR 1280, forge-atualizar lê o porcelain -z, revalidação da volta 1, E1.736)

Revalidação só no delta (`forge-check parecer delta`, intervalo ca81313d..12c4885d; no domínio: `bin/forge-atualizar`, `changelog.d/v049-atualizar-porcelain.md`, `tests/mutantes/v049-atualizar-porcelain.json`, `tests/test_atualizar_tropecos.py`). O veredito anterior, reprovado no head ca81313d (bbd0c422), segue valendo para aquele commit.

Diff total contra a `develop` (Base-sha 3f1c3735) no head 72f319c2: código só em `mudancas_nao_salvas`, `bin/forge-atualizar` +17/-3, dentro do teto H1, um comportamento só (a lista de não salvas); o resto é teste, spec de mutante, fragmento e pareceres.

- ci: 72f319c287ffd548588e91eefe35f78e119c746d verde
- run CI 47606295877 com `headSha` igual ao commit, `completed success`; o descendente 12c4885d só muda `docs/security/` e tem `gh pr checks 1280` todo `pass`, pendente só `bateria (espera parecer)`

## Achados
- A2 (recomendado) bin/forge_versoes.py:423 · da 1.ª rodada, fora do delta e sem mudança: `arquivos_alterados` lê o `--porcelain -z` sem pular a origem do renomeado. Segue como cartão nas ideias, sem bloquear

## Parecer
Aprovado. O A1 (bloqueante) da 1.ª rodada está corrigido, e os achados da segurança que entraram na volta também.

1. A1 do review (nome não UTF-8, sonda S1): `bin/forge-atualizar:54,58` lê bytes e decodifica com `backslashreplace`. O nome só é exibido (`explicar_nao_salvas`, linha 313), então o escape não muda nenhuma decisão; a coluna de status (ASCII) e o NUL saem intactos. Teste `test_nome_que_nao_e_utf8_sai_na_lista_escapado`: rodei com o `bin/forge-atualizar` da ca81313d e ele falha; no head, passa.
2. A1 da segurança (`status.showUntrackedFiles=no`): `-unormal` na linha 54. Mutante M4, teste `test_arquivo_novo_sai_mesmo_com_showuntrackedfiles_no_na_config`.
3. A2 da segurança (rc do git ignorado): linhas 55-57, `SystemExit` com o stderr e "Não mudei nada.", falha fechada antes de qualquer passo que mude algo (chamada em `main`, linha 311). Mutante M3, teste `test_git_status_que_falha_para_sem_mexer`, com índice corrompido e um repositório real, não um falso.
4. Desenho: segue igual ao da 1.ª rodada; o `stderr` também é decodificado com `backslashreplace`, o que é coerente. Guardas mudadas no delta: `if r.returncode != 0` (M3) e a lista de argumentos com `-unormal` (M4), um mutante por linha.
5. Commits: teste antes do conserto (835f70c7, 72f319c2), Conventional Commits em português; fragmento do changelog atualizado.

Rodado à mão na cópia de revisão: `tests.test_atualizar_tropecos` deu 11 testes OK, e `bin/forge-mutante tests/mutantes/v049-atualizar-porcelain.json` matou M1 (linha 61), M2 (linha 64), M3 (linha 55) e M4 (linha 54). Não rodei a suíte completa: o CI do head basta.
