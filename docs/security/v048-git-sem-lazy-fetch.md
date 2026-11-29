---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-git-sem-lazy-fetch
commit: 3bcf94955e214bb00de76716834b563b35502945
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (git sem lazy fetch, PR #1002, E14.331, volta 1)

Gatilhos: controle que guarda a proteção da cópia contra alias (GIT_NO_LAZY_FETCH), script de preparo da estação que executa o git.

Delta lido (`forge-check parecer delta`, `726b8f53..3bcf9495`): no domínio, só `scripts/preparar-estacao.sh` (`:501-531` a função, `:573-583` a chamada); fora do domínio, `tests/test_preparar_estacao.py` (9 testes, rodados localmente: OK) e `tests/mutantes/v048-git-sem-lazy-fetch.json` (10 mutantes). A 1ª rodada fica no git (`a5926dc1`).

- ci: 3bcf94955e214bb00de76716834b563b35502945 verde

## Achados anteriores
- A1 (bloqueante) corrigido: controle positivo em `scripts/preparar-estacao.sh:524`, depois da leitura com a variável (`:523`), na mesma linha de comando; ordem certa (a leitura com a variável que falha não traz o blob, então o controle ainda busca). Sem a busca funcionar, rc 2 com mensagem e o passo sai 1 (`:581-582`). S3 e S7 agora recusam. Teste `test_sem_controle_positivo_a_falha_nao_aprova`.
- A2 (recomendado) corrigido: todos os `git` da prova passam por `env GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git -c init.templateDir= -c protocol.file.allow=always` (`:509`). S4, S5 e S6 sem código do usuário rodando. Teste `test_config_global_do_usuario_nao_entra_na_prova`.

## Sondas
- S1 · função extraída de `:507-531`, git 2.43.0 da máquina (com backport) · espera: rc 0 · obtido: rc 0
- S2 · PATH com invólucro do git que faz unset GIT_NO_LAZY_FETCH · espera: rc 1 · obtido: rc 1
- S3 · invólucro de S2 com GIT_CONFIG_GLOBAL num arquivo com [protocol "file"] allow = never · espera: rc 1 · obtido: rc 1
- S4 · GIT_CONFIG_GLOBAL com core.hooksPath para pasta com pre-commit que grava log · espera: nenhum código do usuário roda · obtido: rc 0, sem log
- S5 · GIT_CONFIG_GLOBAL com init.templateDir com hook post-commit · espera: não roda · obtido: rc 0, sem log
- S6 · GIT_CONFIG_SYSTEM com o core.hooksPath de S4 · espera: não roda · obtido: rc 0, sem log
- S7 · invólucro em que todo cat-file sai 128 (com e sem a variável) · espera: rc 2, "controlar a prova" · obtido: rc 2, mensagem certa
- S8 · GIT_CONFIG_COUNT=1 core.hooksPath no ambiente (não em arquivo) · espera: fora do escopo de A2 · obtido: rc 0, o pre-commit rodou
- S9 · invólucro de S2 com GIT_CONFIG_COUNT=1 protocol.file.allow=never no ambiente · espera: rc 1 · obtido: rc 1 (o -c da linha de comando vence)
- S10 · TMPDIR=/nao/existe · espera: rc 2, passo mktemp · obtido: rc 2, mensagem com o passo

## Conferido
Sem achado: rc 0/1/2 distintos e só o rc 1 dá a mensagem de atualizar o git (`:578-580`); rc 2 sai 1 sem aprovar (falha fechada); `rm -rf "$d"` em todos os retornos depois do `mktemp`; nada vai à rede (só `file://` local); mensagens sem dado sensível. Observação sem caminho de ataque: config injetada pelo **ambiente** do próprio usuário (`GIT_CONFIG_COUNT`/`GIT_CONFIG_PARAMETERS`) ainda entra (um core.hooksPath assim roda o hook, S8), mas não muda o resultado (S9) e não há atacante; fica fora do escopo de A2, que era a config de arquivo global, de sistema e o template.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, a suíte do arquivo de teste e sondas locais com o git 2.43.0 e invólucros, em pasta temporária da sessão; shellcheck e gitleaks ficam com o CI do PR.
