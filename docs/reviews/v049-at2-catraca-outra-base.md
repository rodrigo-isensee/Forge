---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-at2-catraca-outra-base
commit: 7a751adf408dff41346352dded0651b8768cc116
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049 (E1.2701), PR 1573, revalidação da volta 2 (AT2-CATRACA-OUTRA-BASE)

Revalidação (H3, R-REVIEW) no head `7a751adf`. Li só o delta de `forge-check parecer delta docs/reviews/v049-at2-catraca-outra-base.md`, no intervalo `5999cc34..7a751adf`. No domínio estão `bin/forge-fechar`, `changelog.d/v049-at2-catraca-outra-base.md`, `tests/mutantes/v049-at2-catraca-outra-base.json`, `tests/test_fechar.py`, `tests/test_fechar_checks_do_head.py` e `tests/test_forge_fechar.py`. Depois do head só entram pareceres de QA e de segurança (`docs/qa/`, `docs/security/`).

afrouxamento real: não

## Parecer
Aprovado. O A1 de QA e de segurança da volta 1 está fechado: um PR fechado sem merge com o mesmo head agora recusa.

- **Leitura dos PRs pela branch.** O passo 6, em `bin/forge-fechar:1298`, troca `commits/<sha>/pulls` por `pulls?head={owner}:<ref>&state=all`. Essa lista traz todo PR da branch em qualquer estado. O `--jq` recusa qualquer outro número com `.head.sha` igual ao head remoto. PR antigo da branch com outro sha não conta, e há teste para esse caso. Se a leitura falhar, o passo para, como antes. Não afrouxa nada:
  - o PR de outra branch com o sha copiado saiu da lista;
  - mas a rodada dele já não prova este PR, porque o filtro novo de `head_branch` (`bin/forge-fechar:1291`) descarta a rodada.

  Isso também resolve a observação do parecer anterior: um PR empilhado de outra branch, cujo histórico contém o head, deixou de dar recusa à toa.
- **Codificação do nome da branch.** `uri_enc` (`bin/forge-fechar:380-392`) codifica byte a byte e deixa passar só os caracteres não reservados. Conferi no local que o resultado bate com o `@uri` do jq em nome com `/`, espaço, `+`, `&`, `=`, aspas e UTF-8. Assim, o nome entra no `--jq` e na URL sem injeção. O `--ref` já passa por `git check-ref-format` (`bin/forge-fechar:316`). A barra é restaurada só na URL (`${ref_enc//%2F//}`), e o `{owner}` da query é preenchido pelo `gh`.
- **Falso fiel (checklist, item 12).** Em `tests/test_fechar.py`, o falso de `commits/<sha>/pulls` agora omite o PR fechado sem merge, como faz a plataforma. Ele fica só para o mutante que restaura a leitura antiga. O falso novo da lista por branch confere o caminho com uma regex ancorada e exige `--jq`. O teste `test_falso_de_commits_pulls_nao_devolve_o_fechado_sem_merge` prova a diferença entre os dois falsos. Em `tests/test_forge_fechar.py`, o desvio do falso de base passa a incluir `pulls?`. O teste da leitura confere a chamada exata e a ausência de `commits/…/pulls` (item 11).
- **Mutantes.** A spec `tests/mutantes/v049-at2-catraca-outra-base.json` tem 16 mutantes, no teto por spec. Cada guarda nova tem o seu mutante:
  - a volta a `commits/<sha>/pulls`, morta por `test_pr_fechado_sem_merge_da_mesma_branch_e_sha_recusa_ca2`;
  - a remoção da conferência do `.head.sha`, morta por `test_pr_de_outro_sha_da_mesma_branch_nao_conta`;
  - a remoção do filtro de `head_branch`, morta por `test_rodada_de_pr_aberto_de_outra_branch_com_o_mesmo_sha_nao_conta`;
  - a troca da branch da lista, morta pelo teste da chamada exata.

  Os trechos `de` dos mutantes do filtro do próprio número foram ajustados ao texto novo. O CI rodou a spec (`mutação (specs do diff)`, verde no head). No local, o `bin/forge-mutante` recusou por carga da máquina (load no teto), sem executar nada, então vale o CI. No local rodei `tests.test_fechar_checks_do_head` e `tests.test_forge_fechar`: 104 testes, OK.
- **Tamanho.** O delta em `bin/forge-fechar` tem cerca de 15 linhas de código. O item segue abaixo do teto do H1, num comportamento só.

- ci: 7a751adf408dff41346352dded0651b8768cc116 verde
Run 50200908023 (CI) concluído com sucesso, catraca 50200907994 verde; nenhum job falhou ou foi cancelado.

## Achados
- A1 (recomendado) tests/test_fechar_checks_do_head.py:247 · o teste do corpus compara literais com literais e não exercita nem o script nem o falso. Sugestão: servir as sondas S1 a S3 pelo falso de `gh` e aplicar o `--jq` do script, ou remover o teste (a prova já está em `test_falso_de_commits_pulls_nao_devolve_o_fechado_sem_merge`)
