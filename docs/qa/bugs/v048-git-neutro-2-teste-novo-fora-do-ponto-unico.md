# v048-git-neutro-2 - tests/test_git_neutro.py reprovado por test_ambiente_git
- Severidade: alta
- Responsável sugerido: autor da branch (tests/test_git_neutro.py)
- Ambiente: melhoria/v048-git-neutro @ 86cfe853, CI suíte python 3.12 parte 3/5

## Passos para reproduzir
1. Ver o job da parte 3/5 do run 46244626109.

## Resultado esperado
`test_ambiente_git.LeituraEstatica.test_nenhum_modulo_roda_git_sem_o_ponto_unico` verde para todos os módulos.

## Resultado obtido
`test_git_neutro.py:31: env_limpo() não é montado com sem_manutencao` (o git da montagem em sh_git não segue o ponto único).

## Evidência
Log do job 141288920168.
