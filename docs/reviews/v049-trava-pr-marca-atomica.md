---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-trava-pr-marca-atomica
commit: 54912ba914e0e4363c4732d05170b224d1026db9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049

## Sondas

## Parecer
Aprovado (E1.2011, PR 1459, 1.ª rodada). O diff (base a516d1ea) troca, em `tests/test_fechar_trava_pr.py:35`, a gravação direta da marca `merge_preso_ppid` do gh falso por gravação num temporário e `mv` para o nome final, e atualiza o comentário da linha 36; soma o fragmento `changelog.d/v049-trava-pr-marca-atomica.md`. Faz o que a E1.2006 pede: só o teste, sem tocar `bin/forge-fechar`, sem afrouxar asserção. O `mv` dentro do gh falso não cai no `MV_FALSO` (ele só age com destino `*.morta.*` e o teste da linha 176 nem o instala). Nenhuma linha de guarda mudou: sem mutante declarado a exigir. Tamanho: 1 linha de código de teste, dentro do H1.

Provas executadas no head:
- teste alterado sozinho: OK; módulo inteiro `tests.test_fechar_trava_pr`: 19 testes, OK.
- atraso de 1 s injetado entre o `echo` no temporário e o `mv`: o teste segue OK (o laço nunca vê o arquivo final vazio).
- forma antiga com o arquivo final criado vazio e 1 s de atraso antes do `echo`: `ValueError: invalid literal for int() with base 10: ''`, a mesma falha do run 49209312020; a correção cobre a corrida.

Fora do bloco (não bloqueia): a seção "Critério de reversão" do corpo do PR está vazia; para mudança só de teste, reverter o commit basta, e o autor pode escrevê-lo ao marcar pronto.
- ci: 54912ba914e0e4363c4732d05170b224d1026db9 verde
checks do run 49211663409 concluídos e verdes no commit, fora `bateria (espera parecer)`, que espera este parecer.
- suíte: rc=0 módulos=tests.test_fechar_trava_pr
