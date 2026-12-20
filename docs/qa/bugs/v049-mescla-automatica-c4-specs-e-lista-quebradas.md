# RB6 (PR 1599, head 4d45642f) deixa a suíte do CI vermelha: 4 mutantes de specs antigas ficam sem âncora e um teste cita `README.md` fora da lista

- Severidade: alta (a `bateria` do head fica vermelha, partes 7/10 e 9/10; o merge exige tudo verde)
- Responsável sugerido: devops-engineer (autor do E1.2937)
- Ambiente: head 4d45642f, python 3.12 no CI (run 50498465936, jobs 155816431337 e 155816431370) e python 3.14 local

## Passos
1. Na cópia do head: `python3 tests/test_forge_mutante.py ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`.
2. Na cópia do head: `python3 tests/test_reval_delta.py Guarda.test_caminho_de_texto_so_e_citado_como_a_lista_conhece`.

## Esperado
Os dois passam (na base passam): toda spec confere com a fonte atual e nenhuma citação nova de caminho de texto escapa da lista.

## Obtido
1. FAIL: `de` fora da fonte em `tests/mutantes/v049-merge-esperar-pareceres.json: E2` (o texto virou `descende do $nome_de`, pela extração da `so_commits_de_parecer`) e em `tests/mutantes/v049-mescla-automatica-c3-2.json: M15, M16, M17` (o `for pasta in reviews qa security; do` agora aparece duas vezes, pelo laço novo do RB6: âncora ambígua).
2. FAIL: `(a) tests/test_fechar_automatico.py · README.md: 1 linhas, a lista diz 0` (o `test_commit_em_outro_arquivo_depois_do_parecer_para` cita `"README.md"` na linha 473).

## Evidência
Saídas acima, iguais no CI. Correção: alinhar o `de` das quatro specs no mesmo commit (âncora única) e tirar a citação de `README.md` do teste (ou levá-la à lista, com o parecer de segurança). Os quatro mutantes continuam valendo como guardas das linhas movidas.
