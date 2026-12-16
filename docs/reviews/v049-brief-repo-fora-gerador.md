---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora-gerador
commit: 3b2d64b9c1e64d7d1c9b61743503059561a95cf0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2355, PR 1511, revalidação da volta E1.2342)

Revalidação (H3, `R-REVIEW`) em 3b2d64b9, feita por outra instância, não a autora. Li só o `forge-check parecer delta docs/reviews/v049-brief-repo-fora-gerador.md`, no intervalo fd9ba7a1..3b2d64b9 (5 commits da volta). No domínio estão `bin/forge-check`, o fragmento do changelog, as specs `tests/mutantes/v049-brief-repo-fora-gerador.json`, `-2.json`, `-3.json` e `z075-autoconfere-brief.json`, e `tests/test_brief_repo_fora_gerador.py`.

## Achados

- A1 (recomendado) bin/forge-check:11848 · O nome da branch do parecer é `<branch>-parecer-<papel>-<sha12>`. Se o brief sai de novo para o mesmo papel no mesmo Revisar-sha (uma instância trocada, como nesta etapa), o `worktree add -b` falha com `a branch named ... already exists` (rc=255, sondado). A falha é visível; vira cartão.

## Parecer

Aprovado. O bloqueante A1 da 1.ª rodada está resolvido, e os A1 e A2 da segurança também.

- A1 da 1.ª rodada (commit do parecer em HEAD solto) · bin/forge-check:11772 e :11748 · No parecer, a cópia agora cria uma branch própria (`--no-track -b <ramo> <cópia> <Revisar-sha>`), e o ENVIO_LOCAL dá o nome dessa branch e diz que o dono a junta à branch do item. `test_commit_do_parecer_cai_na_branch_que_o_envio_nomeia` roda o comando que o brief imprime, commita nele e confere que o commit fica em exatamente uma branch, a mesma que o envio nomeia. Isso é a sonda S1 transformada em caso de teste, e confere o destino do commit, não o texto.
- Shas no repositório do código · bin/forge-check:11835 e :11843 · Com `--codigo-em`, o Base-sha sai de `refs/heads/<base>` e o Revisar-sha sai de `sha_a_revisar(codigo_em, "refs/heads/<branch>")`, ambos no repositório do código. O `ref_publicada` não acha `refs/remotes/origin/refs/heads/...` e devolve a própria ref, então a ref cheia não muda o comportamento. Sem a opção, o caminho do controle fica como estava (a linha do Revisar-sha sem `--codigo-em` não mudou). `test_revisar_sha_e_base_sha_saem_do_repositorio_do_codigo` e `test_tag_homonima_nao_sombreia_a_branch` cobrem os dois shas e as duas cópias (autor e parecer) com tag homônima.
- Guardas e mutantes (V2) · Cada linha de guarda mudada tem mutante declarado, com teste de comportamento do ramo de falha. São elas: a escolha do repositório da base em :11835, o `or PREENCHER` do Base-sha (na spec `-3.json` e na `z075-autoconfere-brief.json`, ajustada à linha nova), o `if codigo_em` e o `or PREENCHER` do Revisar-sha em :11843-11844, o `if parecer` da forma em :11772 e o `if etapa in ETAPAS_DE_PARECER else None` em :11875. As quatro pernas `mutação (specs do diff)` do CI estão verdes. Rodei `python3 -m unittest tests.test_brief_repo_fora_gerador` com o teste do Base-sha ausente de `tests.test_etapa_do_brief`: 17 testes, OK.
- Tamanho (H1) · O item soma 63 linhas inseridas em `bin/` contra a base, dentro do teto, e tem um comportamento só.
- Legibilidade (checklist 3) · `ramo_do_parecer` é calculado sempre, mas só é usado com `--codigo-em` em etapa de parecer. É barato e mantém o `format` simples. O fragmento do changelog cobre a mudança da volta.
- Commits (checklist 9) · São 5 commits coerentes, em Conventional Commits em português. O `fb116606` desfaz a mudança na linha do Revisar-sha sem `--codigo-em` que o `a11a91f0` tinha acompanhado na spec, e a linha volta intacta.
- A1 · bin/forge-check:11848 · Problema e sonda no bloco Achados. Sugestão: na reemissão para o mesmo sha, o brief diz para reusar a branch existente, ou o nome ganha um sufixo da instância. Severidade: recomendado (falha visível, sem dado perdido).

- ci: 3b2d64b9c1e64d7d1c9b61743503059561a95cf0 verde
`gh pr checks 1511` no head, run 49575923342 com headSha 3b2d64b9: suíte 1-10, instalação, as quatro specs de mutação, catraca (conferência), bateria (passos, verificações longas, pareceres) e teto de pulados verdes. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
