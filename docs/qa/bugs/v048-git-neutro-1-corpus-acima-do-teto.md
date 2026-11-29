# v048-git-neutro-1 - corpus dos hooks acima do teto (test_corpus_nos_dois_hooks)
- Severidade: alta
- Responsável sugerido: autor da branch (bin/forge-check, git())
- Ambiente: melhoria/v048-git-neutro @ 86cfe853, CI suíte python 3.12 parte 4/5

## Passos para reproduzir
1. Ver o job da parte 4/5 do run 46244626109 (suíte 3.12).

## Resultado esperado
`test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` verde: processos do corpus dentro do teto.

## Resultado obtido
AssertionError: lista com "6092098 interpretador, acima do teto de ..." diferente de []. O custo declarado (+0,008%, tests/provas/v0479-corpus-custo.md) não vale no CI.

## Evidência
Log do job 141288920151 (gh run view 46244626109 --log-failed).
