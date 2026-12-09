---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-temp-fora-da-copia
commit: 7e64b338c4e1d58e89ad70f6c50523184f73624e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1101, PR 1349, cartão TESTE-TEMPORARIOS-NA-RAIZ-DA-COPIA)

- ci: 7e64b338c4e1d58e89ad70f6c50523184f73624e verde

## O que foi lido
Diff `9fb03eb3..7e64b338` (1 commit): `tests/modelo_git.py` (+21: `pasta_temporaria_base` e `pasta_temporaria`), 11 trocas em `tests/test_hooks.py` e 1 em `tests/test_forge.py` (só a linha que cria a pasta; nenhuma asserção mudou), `tests/test_teste_temp_fora_da_copia.py` (novo), a spec de mutantes e o fragmento `changelog.d/`.

## Checklist
- Escopo: faz o que o E1.1100 pede (12 chamadas `forge-hook-`/`forge-modelos-`); as demais chamadas `mkdtemp` ficam fora, como o cartão diz. Código dentro do teto do H1.
- Não afrouxa regra: `tests/config.json` (invariantes) intacto; nos testes de controle de `tests/test_hooks.py` muda só a base da pasta temporária. No CI (TMPDIR fora da cópia) a pasta é a mesma de antes; no sandbox a pasta sai de dentro do repositório real, o que deixa os testes de hook mais isolados, não menos.
- Pasta acima da cópia como último recurso: só vale com TMPDIR dentro da cópia e `/tmp` e `/var/tmp` sem escrita. Sondado nesta máquina: `/tmp`, `/var/tmp` e `/workspaces` dão `os.access(W_OK)` falso; o clone principal cai no `RuntimeError` com motivo (falha alta, não suja nada); a cópia em `~/.forge-contrib/wt/<nome>` cai em `wt/`, ignorada pelo `.gitignore` do repositório de contribuição (`/*`); a cópia de projeto em `.forge/wt/` também é ignorada (`/.forge`). A exceção está no achado A1.
- Guardas: as 4 condições e o padrão das candidatas têm mutante declarado em `tests/mutantes/v049-teste-temp-fora-da-copia.json`, todos mortos nesta revisão; o da troca do último recurso morre por erro (`RuntimeError` do próprio código, comportamento, não sintaxe). Teste de subprocesso limpa o ambiente e usa `-I`. O teste por AST das chamadas é complementar; o comportamento é provado pelo subprocesso com TMPDIR na raiz.
- Testes rodados um por vez (`FORGE_SUITE_PROCS=1`): `tests.test_teste_temp_fora_da_copia` (9 OK); de `test_hooks`: `test_raiz_de_estado_no_clone_do_forge`, `test_suite_do_forge_e_pesada`, `test_entrada_invalida_libera`, `test_politica_de_conformidade_malformada_bloqueia`, `test_erro_interno_com_lista_de_permissao_falha_fechado` (pulado no sandbox, roda no CI), `test_varredura_do_vigia_nao_desce_em_pastas_ignoradas`, `test_vigia_estado_e_leitura_do_git_status`, `PesadoClassePelosArgumentos`; `test_forge.HookPrePush`: todos OK. A suíte inteira: CI do head verde.
- Commit limpo, Conventional Commits em português, fragmento de changelog presente.

## Achados
- A1 (recomendado) tests/modelo_git.py:29 · O último recurso (pasta acima da cópia) cai em outro repositório se a cópia é worktree aninhada não ignorada (`.claude/worktrees/<x>` no clone do Forge). Sugestão: pular essa pasta se estiver em repositório git sem ignorar, ou falhar com motivo.

## Parecer
Aprovado no head 7e64b338. A troca é mínima, não mexe em asserção nem em invariante, os mutantes das guardas morrem e o CI do head está verde. A1 é recomendado: só dispara com TMPDIR na cópia, `/tmp` e `/var/tmp` sem escrita e cópia fora dos locais padrão (ADR 0009 manda as worktrees para `~/.forge-contrib/wt/`); vira cartão depois do merge.
