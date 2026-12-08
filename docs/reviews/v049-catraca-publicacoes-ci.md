---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-publicacoes-ci
commit: 952ba7d3e0c0759707a35b05a359a8d608dcfaa9
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1062), PR 1340, PR-2 do desenho catraca-aprovado-forjado

Base `a26f36fb`, head `952ba7d3`. Diff: `.github/workflows/ci.yml` (+40 -1: passo novo no job `pareceres`, três permissões de leitura e `--publicacoes` condicionado ao `--help`), `tests/test_ci_workflow.py` (+187, 10 testes) e `changelog.d/v049-catraca-publicacoes-ci.md`.

## Achados
- A1 (bloqueante) .github/workflows/ci.yml:701 · `--argjson m "$comentarios"` põe o JSON no argv; acima de 128 KB (MAX_ARG_STRLEN) o jq não executa e o job fica vermelho em toda rodada (S1). 3 comentários de 60 mil caracteres bastam. Monte pelo stdin ou por arquivo (`--slurpfile`). A linha 698 tem o mesmo problema.
- A2 (bloqueante) tests/test_ci_local.py:336 · o CI do head está vermelho: `test_guarda_de_permissoes_ve_env_do_job_e_token_sem_permissao` e `test_pareceres_e_job_proprio_obrigatorio_e_fora_do_caminho_da_suite` ainda esperam só `contents` e `checks` no job `pareceres` (:336 e :356; parte 1/10 do run 48169788780).
- A3 (bloqueante) tests/mutantes/v047-ci-parecer-job.json:63 · o `de` do mutante do teto de 5 min do job (J9) deixou de casar com o ci.yml (as permissões novas e o passo novo ficam entre `checks: read` e `- name: Parecer`); `test_forge_mutante.ConferirTodas` reprova (parte 6/10).
- A4 (bloqueante) tests/test_ci_workflow.py:424 · `test_ambiente_git.LeituraEstatica` reprova: "`env` não é montado com sem_manutencao" no `git` local de `PassaPublicacoesSoSeOScriptDeclara.rodar` (parte 5/10).
- A5 (bloqueante) .github/workflows/ci.yml:688 · faltam os mutantes declarados das guardas do diff (`|| return 1`, `|| falha`, `[ -lt 100 ]`, `if ... grep`): o corpo do PR cita 12, mas não há `tests/mutantes/v049-catraca-publicacoes-ci.json` (e `-2.json` acima de 8) no commit.
- A6 (recomendado) .github/workflows/ci.yml:696 · uma leitura de statuses por commit, em série, dentro do `timeout-minutes: 5`: PR de 250 commits faz 250 chamadas ou mais. Meça no PR-4 ou leia só os commits que algum parecer cita.
- A7 (recomendado) .github/workflows/ci.yml:686 · a forma "é lista" depende do filtro errar em `.[]`; uma página que seja objeto de objetos passa. Um `jq -e 'type == "array"'` na página deixa a guarda explícita.

## Sondas
- S1 · `PublicacoesDoPr` com `publicar(dona)` e mais 3 comentários de "x"*60000 (limite do GitHub 65536) · espera: rc 0 e publicacoes.json gravado · obtido: rc 1, "publicações: JSON não montado; rode de novo", `/usr/bin/jq: Argument list too long`
- S2 · o mesmo com 3 comentários de "x"*30000 (controle) · espera: rc 0 · obtido: rc 0

## Desvios do autor
- **`pull-requests: read` a mais:** aceito. O endpoint `pulls/{n}/commits` pede a permissão Pull requests (o desenho, linha 84, listou só `statuses` e `issues`). Ela é só de leitura e já existe no `ci.yml:53`. O script segue rodando sem token (`env -u TOKEN_DE_LEITURA`, testado). Quem julga o token é a segurança.
- **229 linhas contra o teto de 150:** não há excesso. Pelo H1 (`tamanho-por-item.md`), no Forge só conta código: são 41 linhas em `.github/` (40 adições e 1 remoção). Os 187 de `tests/` e o fragmento ficam fora, e o desenho estimava ~60. O PR não precisa da linha `teto:`.
- **Um comportamento só:** sim. O JSON é gravado e entregue ao script só se a base o declarar. Os dois testes do `--help` cobrem a mesma entrada.

## Fidelidade ao corte PR-2 e ao contrato de `conferir_publicacao`
- O contrato bate com o que `tests/catraca.py:2452` lê. `commits` é uma lista de sha40 lida de `pulls/<n>/commits`. Os `statuses` vêm por sha, com `id`, `created_at`, `context`, `state`, `description`, `target_url` e `creator.login`: `fp.quando` exige `created_at` e `id` int, e `fp.login` lê `creator`. Os `comentarios` trazem `id`, `html_url`, `body` e `user.login`. Os contextos do filtro são `CONTEXTOS` (teste). O passo não filtra por conta, então o A5 fica com o script (CA1, lista positiva).
- A8 cobre falha da API nas três leituras, 3 páginas cheias, sha fora da forma (não vira caminho), resposta que não é lista e remoção do JSON velho. O efeito é rc 1 com "rode de novo", como pedem a CA2 e a CA4.
- CA5: o JSON não é lido até o PR-4. O `--publicacoes` só vai ao script se o `--help` da base o declarar, então a base atual, com argparse estrito, não quebra.
- O A1 contraria o critério de reversão da emenda: um PR legítimo ficaria vermelho sem push novo. O A1 é do PR-2 porque o passo já falha antes do PR-4.

## Verificação
- CI do head 952ba7d3 vermelho no run 48169788780: partes 1, 5 e 6 da suíte (A2 a A4) e o agregador `bateria`. `catraca (espera rótulo)` espera o dono.
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_ci_workflow`: 27 testes OK (os módulos que caem no CI são outros).
- `actionlint` e `zizmor` não foram rodados (ausentes na estação, como diz o PR). Fica para o parecer de devops.

## Parecer
Reprovado. Os desvios estão justificados e a forma do JSON é fiel ao contrato do PR-1. Bloqueiam: a montagem pelo argv, que quebra com comentários grandes (A1); o CI vermelho por testes e spec que o diff desatualizou (A2 a A4); e a falta da spec de mutantes das guardas novas (A5). Na volta, `forge-check parecer delta` lê só o que mudou.
