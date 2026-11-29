---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-git-neutro
commit: 1ea120bab8596179c96c1c3241160dc8ebdf9aa6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.292, PR 996, revalidação da volta 1 no head 1ea120ba)

Escopo: só o delta `86cfe853..1ea120ba` (`forge-check parecer delta docs/reviews/v048-git-neutro.md`). O resto da branch ficou como lido na 1.ª rodada (E14.256, reprovada em 86cfe853). Critério: o mesmo da rodada anterior, sem `critério mudou:`.

- delta lido: `bin/forge-check` (GIT_NEUTRO, GIT_FILTRO, GIT_VALORES, GIT_SEM_TRANSPORTE, `git_sem_filtros`, `git`), `tests/test_git_neutro.py`, `tests/test_fechar_corte.py`:39-50, `tests/apoio_volta_unica.py`:232-237, `tests/mutantes/v048-git-neutro.json` (M5 a M7), `tests/mutantes/v048-git-neutro-3.json` (M13 a M18), `tests/provas/v0479-corpus-custo.md` (seção da volta 1), `changelog.d/v048-git-neutro.md`.
- ci: 1ea120bab8596179c96c1c3241160dc8ebdf9aa6 verde

## Fechamento dos achados da 1.ª rodada
- A1 fechado: o `env_limpo()` de `tests/test_git_neutro.py` passa por `ambiente_git.sem_manutencao`. A parte 3/5 do CI (`test_ambiente_git`) está verde no head.
- A2 fechado: a medida foi refeita sobre a develop em 62d6f42f e o laço por chave saiu (duas trocas do `re` sobre `--name-only`). Assim as chaves `filter.lfs.*` do runner não pesam mais no custo. Teto 6090571 (+586, total 0,341%, abaixo de 0,5%), com prova em `tests/provas/v0479-corpus-custo.md`. A parte 4/5 está verde.
- A3 fechado: o falso de `tests/test_fechar_corte.py` acha o subcomando como o git acha: pula `-C`/`-c` com o valor e as opções `-*` (o `--config-env=` do `git()` vai na forma com `=`), e casa o nome exato (checklist 12). `test_marca_que_nao_mede_nao_envia` passa.

## Leitura (regras "leitura" do praticas.md que alcançam o delta)
- Drivers de merge: `merge.<d>.driver` entra no `GIT_FILTRO`, e a segunda troca o aponta para `FORGE_GIT_FALHA` (`false`), que cai no conflito. É falha fechada. O `merge-tree` não está em `GIT_SEM_FILTRO`, então sempre lê a config. O teste pelo `git()` direto e o de ponta a ponta pelo hook `parecer` matam o M13.
- `log.showSignature=false` no GIT_NEUTRO cobre o `log` e o `show`, que pulam a leitura da config.
- `GIT_ALLOW_PROTOCOL=none` e `GIT_NO_LAZY_FETCH=1` valem só fora de `GIT_REDE` (`ls-remote`, `fetch`). O `ls-remote` segue funcionando (M18). Nenhum `git()` de `bin/` e `hooks/` roda `push`, `pull` ou `clone` por esse ponto, então fora dos casos de ataque o comportamento não muda.
- Leitura por `re`: com `-z --name-only`, cada nome sai como `chave\0`. Como nome não tem NUL, a primeira troca pega todos. A segunda acha o `=` final porque `[^\0]*` é guloso, e o nome com `=` segue certo. Se um nome de filtro tiver o texto `--config-env=merge.` no meio, ele recebe `false` em vez de vazio: ainda é falha fechada e nada roda.
- Tamanho: o delta em `bin/forge-check` tem cerca de 20 linhas de código e o item soma pouco mais de 50, dentro do H1, com um comportamento só (a config da pasta não executa nada).
- A segurança fica com o parecer do `security-engineer` (`R-SEGURANCA`) e não é refeita aqui.

## Verificadores
- `python3 -m unittest tests.test_git_neutro tests.test_fechar_corte`: 44 testes, OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v048-git-neutro-3.json tests/mutantes/v048-git-neutro.json`: M13 a M18 e M1 a M8 morreram.
- CI do head 1ea120ba (run 46247994387, `headSha` conferido, `success`): as cinco partes da suíte, a instalação e o teto de pulados estão verdes.

## Parecer
Aprovado. Os três bloqueantes da 1.ª rodada estão fechados. O que a segurança apontou (A1, A4, A5) entrou com teste de comportamento e um mutante por guarda, e o CI do head está verde.
