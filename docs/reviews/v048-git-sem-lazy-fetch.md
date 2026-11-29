---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-git-sem-lazy-fetch
commit: 3bcf94955e214bb00de76716834b563b35502945
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.329), PR 1002, 2ª rodada (delta da volta 1) no head 3bcf9495

- ci: 3bcf94955e214bb00de76716834b563b35502945 verde

Delta lido: `forge-check parecer delta docs/reviews/v048-git-sem-lazy-fetch.md`, intervalo `726b8f53..3bcf9495`, domínio `scripts/preparar-estacao.sh`, `tests/mutantes/v048-git-sem-lazy-fetch.json` e `tests/test_preparar_estacao.py`. Rodei à mão só o que o diff toca: `tests.test_preparar_estacao` (9 testes, OK), `shellcheck scripts/preparar-estacao.sh` (limpo) e `bin/forge-mutante tests/mutantes/v048-git-sem-lazy-fetch.json` (M1 a M10 morreram). O `--cobertura --base 726b8f53` diz `não coberto: scripts/preparar-estacao.sh` (a ferramenta não lê shell), então conferi as guardas lendo o diff e sondando as que não têm mutante declarado.

## Revalidação dos achados da 1ª rodada
- A1 (isolamento): resolvido. Todos os comandos da prova rodam por `env GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git -c init.templateDir=`. `test_config_global_do_usuario_nao_entra_na_prova` põe gpgsign com `gpg.program=false`, `protocol.file.allow=never` e um `core.hooksPath` com hook no HOME: o git novo passa, o antigo recusa e o hook não roda. O M10 morre.
- A2 (mensagem própria por caso): resolvido. A função devolve 0 respeita, 1 ignora, 2 erro de montagem ou de controle, e o 2 traz o passo no stderr. A mensagem de atualizar o git só sai com rc 1. Os testes do mktemp, do init e do commit conferem o passo e a ausência de "ignora GIT_NO_LAZY_FETCH". O controle positivo (a leitura sem a variável tem de funcionar) tem o próprio teste, e o M9 morre.
- A3 (as três guardas com mutante): resolvido. M5 cobre o mktemp, M6 o `if tem git`, M8 o `exit 1` da recusa e M7 o `exit 1` do erro de montagem. Cada um tem teste do ramo de falha, e todos morrem.
- A4 (falso positivo com `protocol.file.allow=never`): resolvido pelo isolamento. O mesmo teste do A1 o cobre.

## Achados
- A5 (recomendado) scripts/preparar-estacao.sh:515 · o ramo `passo="git clone --filter=blob:none"` não tem mutante nem teste. Com ele trocado por `:`, a suíte segue verde (S1): a falha do clone sai como "não consegui controlar a prova" em vez do passo. A recusa continua fechada (exit 1), só a mensagem fica errada. Falta um teste com clone que falha.
- A6 (recomendado) tests/mutantes/v048-git-sem-lazy-fetch.json:4 · a spec tem 10 mutantes num arquivo só, e a regra manda abrir `v048-git-sem-lazy-fetch-2.json` quando passa de 8. A catraca não barrou.

## Sondas
- S1 · mutante sondado `then passo="git clone --filter=blob:none"` → `then :`, rodado com `tests.test_preparar_estacao` · espera: morre · obtido: sobreviveu. Também sondei `if [ -n "$passo" ]` → `if false`, o `return 2` do controle → `return 0` e `if [ "$rc_lazy" = 0 ]` → `if true`: os três morreram.

## Parecer
Aprovado. Os quatro achados da 1ª rodada estão fechados. A prova não herda mais a config do usuário nem a do sistema, tem controle positivo e separa o git que ignora a variável do erro de montagem, com o passo na mensagem. As guardas pedidas têm mutante e teste do ramo de falha. O código mudado fica bem abaixo do teto H1. A5 e A6 são recomendados e viram cartão depois do merge.
