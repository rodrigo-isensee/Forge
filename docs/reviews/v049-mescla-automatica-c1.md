---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c1
commit: fd05f7e231dc98524fc3a26de9e38974d0454bcf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2712, PR 1584, revalidação da volta 1 do 1º corte da mescla automática)

Revalidação (H3, R-REVIEW): lido só o delta `forge-check parecer delta docs/reviews/v049-mescla-automatica-c1.md`, intervalo `8e777c55..fd05f7e2`, domínio código e testes: `bin/forge-fechar`, `tests/test_fechar.py`, `tests/test_fechar_automatico.py`, `tests/mutantes/v049-mescla-automatica-c1.json` e a spec nova `tests/mutantes/v049-mescla-automatica-c1-3.json`. Fora do delta nada foi relido. O commit seguinte ao revisado (`f03c804e`) só traz o parecer de segurança.

## Parecer
Aprovado. Todos os pontos da 1ª rodada estão resolvidos, e o delta não trouxe bloqueante novo.

- **Review A1 (bloqueante), resolvido.** `test_diff_que_nao_le_para_sem_merge` faz o `git diff` do 3c falhar com `diff.renames` inválido e espera `não li os arquivos` sem merge. A spec `-3.json` declara um mutante por guarda:
  - o `|| die` de `bin/forge-fechar:2629` trocado por `|| :` morreu;
  - o `if cod:` de `bin/forge-fechar:2625` trocado por `if False:` morreu.
  As duas sondas S1 e S2 da 1ª rodada agora morrem.
- **Segurança A1, resolvido.** O título agora é testado inteiro no próprio `--jq` (`ascii_downcase | contains("afrouxa-regra")`, `bin/forge-fechar:2608`), e o `read` lê só o booleano.
  - `test_citacao_na_2a_linha_do_titulo_tambem_para` passa o `--jq` real pelo `jq`, com a citação na 2ª linha e em caixa mista, e espera a parada.
  - O mutante que troca o booleano por `false` morreu.
  - O caso de controle (título de várias linhas sem a citação segue) também é testado.
  - A guarda do título (`bin/forge-fechar:2616`) passou a ser `!= false`: valor inesperado também para. O mutante dela, atualizado na spec principal, morreu.
- **QA A3, resolvido.** `test_base_fora_da_develop_recusa` afirma a frase `base fora do fluxo: origin/homolog`.
- **Review A2, resolvido no corpo do PR.** A caixa do rótulo está desmarcada. O corpo diz "Rótulo: não se aplica neste corte" e explica que `bin/forge-fechar` é sensível, e não protegido.
- **Review A3 e QA A1, na lista do 2º corte do corpo.** Os dois itens estão lá: "RB4, 1º item: a catraca pediu ou pede o rótulo" e "pôr bin/forge-fechar na PROTEGIDOS da catraca".

Conferido na leitura do delta: um login vazio desloca os campos do `read` e cai na parada do título, com mensagem imprecisa, mas a falha continua fechada. Login nulo vira `null` e para no `bot != false`. Não é achado.

**afrouxamento real: não.** O delta só estreita: título inteiro no `--jq`, e qualquer valor diferente de `false` para. Nada chama `--disparo`.

Ferramentas, citadas sem refazer:
- Nesta cópia rodei só o teste do item e os mutantes declarados no head `fd05f7e2`:
  - `python3 -m unittest tests.test_fechar_automatico`: 17 testes OK;
  - `bin/forge-mutante --processos 1` na spec `-3.json`: os três morreram;
  - o mutante da guarda do título na spec principal (`--ids`): morreu.
- No CI do head, os jobs de mutação das três specs passaram.

- ci: fd05f7e231dc98524fc3a26de9e38974d0454bcf verde
Run 50225718441 (CI): 20 jobs verdes, 5 pulados, e só `bateria (pareceres)` e `bateria` vermelhos, que esperam os pareceres. A catraca (run 50225747016, as duas partes) está verde.
