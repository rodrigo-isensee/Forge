---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-git-sem-lazy-fetch
commit: 726b8f53721812d42bfbb25110d4a3ba5cd76734
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.309), PR 1002, 1ª rodada no head 726b8f53

- ci: 726b8f53721812d42bfbb25110d4a3ba5cd76734 verde

Run 46251831245 do `726b8f53` concluído com sucesso (suíte 1 a 5, bateria, instalação, teto de pulados). Rodado à mão só o que o diff toca: `tests.test_preparar_estacao` (4 testes, OK), `shellcheck scripts/preparar-estacao.sh` (limpo), `bin/forge-mutante tests/mutantes/v048-git-sem-lazy-fetch.json` (M1 a M4 morreram). O `--cobertura --base 1bc33680` diz `não coberto: scripts/preparar-estacao.sh` (a ferramenta não lê shell), então conferi as guardas lendo o diff.

## Achados
- A1 (bloqueante) scripts/preparar-estacao.sh:507 · a prova lê a config global do usuário: com `commit.gpgsign=true` o commit do repo descartável falha e a preparação recusa com "este git ignora GIT_NO_LAZY_FETCH, atualize o git", que não resolve; isole com GIT_CONFIG_GLOBAL=/dev/null e GIT_CONFIG_NOSYSTEM=1 (S1)
- A2 (bloqueante) scripts/preparar-estacao.sh:561 · falha ao montar a prova (mktemp, init, commit, clone) sai com a mesma mensagem de "git ignora a variável"; o brief pede recusa com mensagem acionável: separe o erro de montagem (com o passo que falhou) do diagnóstico de git antigo, cada um com teste
- A3 (bloqueante) tests/mutantes/v048-git-sem-lazy-fetch.json:1 · guardas mudadas sem mutante declarado (um por linha, R-REVIEW): `|| return 1` do mktemp (:506), `if tem git` (:557) e o `exit 1` da recusa (:562); declare-os e dê teste do ramo de falha a cada um
- A4 (recomendado) scripts/preparar-estacao.sh:512 · com `protocol.file.allow=never` na config global, um git antigo não consegue a busca preguiçosa e passa como "respeita" (falso positivo, deduzido; o git 2.43.0 daqui respeita e não reproduz); o isolamento do A1 também fecha isto

## Sondas
- S1 · HOME com .gitconfig `[commit] gpgsign=true` e `[gpg] program=false`, chamando git_respeita_no_lazy_fetch com o git 2.43.0 que respeita a variável · espera: rc 0 (o git respeita) · obtido: rc 1, "error: gpg failed to sign the data" e "fatal: failed to write commit object"

## Parecer
Reprovado. O desenho está certo: a conferência é pelo comportamento, não pela versão; o repositório de prova é descartável, sem rede, e some no fim; os modos `--container`, `--ferramentas` e `--verificar` saem antes do passo novo; a guarda falha fechada. Três coisas impedem o merge:

- scripts/preparar-estacao.sh:507 · a prova herda a config global e a do sistema do usuário. A sonda S1 mostra que um `commit.gpgsign=true` (comum em estação de dev) faz a preparação recusar um git bom e mandar atualizar o git, o que não resolve, e a estação não prepara. Sugestão: rode os comandos da prova com `GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1` (e silencie o stderr do commit) e teste isso com um `.gitconfig` com gpgsign no HOME do teste. Severidade: bloqueia.
- scripts/preparar-estacao.sh:561 · erro de montagem e git antigo dão a mesma mensagem. A recusa por falha de montagem é pedida, mas a mensagem tem de dizer o que fazer naquele caso. Sugestão: a função devolve códigos distintos (por exemplo 1 = ignora a variável, 2 = a prova não montou) e o passo imprime uma mensagem para cada um; o teste `test_clone_parcial_que_nao_sai_nao_conta_como_respeito` passa a conferir o texto. Severidade: bloqueia.
- tests/mutantes/v048-git-sem-lazy-fetch.json:1 · faltam mutantes para três guardas do diff (mktemp, `if tem git`, `exit 1`). Severidade: bloqueia.
- scripts/preparar-estacao.sh:512 · falso positivo deduzido com `protocol.file.allow=never`; o isolamento do primeiro ponto já o fecha. Severidade: recomendado.
