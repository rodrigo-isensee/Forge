---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r10-lista-protegida
commit: 4d097b4bfc7f19c569895646fba372c7925cda73
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 (E1.1553, PR 1403, G2 R10)

Escopo lido: `git diff 34899e71..4d097b4b` (3 arquivos: `tests/catraca.py` +1, `tests/test_catraca.py` +133, `changelog.d/v049-g2-r10-lista-protegida.md`).

- ci: 4d097b4bfc7f19c569895646fba372c7925cda73 vermelho (run 48768325611: `suíte (python 3.12, parte 6/10)` falhou; o resto verde fora `bateria`, que espera o parecer)
- D2 conferido: dos 11 PRs abertos (`gh pr list --state open`), nenhum toca `.github/pareceres-lista-fechada.json` (`gh pr view <n> --json files`, prefixo exato).

## Achados
- A1 (bloqueante) tests/catraca.py:51 · O caminho novo em PROTEGIDOS aparece literal em bin/forge-fechar:2472; tests/test_fechar.py:831 (lista de controles não copiada no script) falha no CI do head (parte 6/10). Corrigir o teste ou o script, com a regra explícita.

## Sondas
- S1 · CI run 48768325611, job 149925837470, test_fechar.Fechar.test_lista_de_controles_vem_da_catraca_e_nao_e_copiada_no_script · espera: ok · obtido: AssertionError '.github/pareceres-lista-fechada.json' unexpectedly found no texto de bin/forge-fechar

## Parecer
Reprovado. A mudança em si é a pedida (R10: a lista fechada em PROTEGIDOS, por prefixo) e os testes cobrem criar, mudar, mover, apagar, pasta e link no caminho, espaço só (não é acréscimo inerte), os três leitores, o corte sem rótulo e a dispensa do dia a dia.

O bloqueio é defeito provado pelo CI: `test_fechar.py:828-831` exige que nenhum item de `catraca.PROTEGIDOS` apareça no texto de `bin/forge-fechar` (fora `tests/catraca.py`), e o `forge-fechar` cita a lista em `git cat-file -e "$base_2b:.github/pareceres-lista-fechada.json"` (linha 2472). Saídas para o autor decidir: (a) acrescentar a lista à exceção do teste, com o motivo (o script lê o arquivo, não copia a lista de controles), ou (b) fazer o `forge-fechar` obter o caminho de `bin/forge_pareceres.py` (`LISTA_FECHADA`). A (a) é a menor e não muda código de controle; a (b) tira a terceira cópia do caminho, mas mexe num script de fechamento. Na volta, CI verde no head novo e revalidação pelo delta.
