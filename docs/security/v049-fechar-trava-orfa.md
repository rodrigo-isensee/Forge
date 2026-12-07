---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-orfa
commit: 5187e99287d9aa5cdebb0f78d1feebcb27115a89
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049, trava órfã no forge-fechar (E1.780), PR 1289, volta 1

**Afrouxa: não.** Gatilhos: controle do Forge (`bin/forge-fechar`, guarda de merge), arquivo de estado da trava em `~/.forge-contrib/run`.

Etapa E1.798. A rodada 1 (reprovada, head a9b99433) está no git. Delta lido (`forge-check parecer delta`): `a9b99433..5187e992`, `bin/forge-fechar` (o `wait "$dorme_pid"` no `fim`) e `tests/test_fechar_trava_pr.py` (o teste de abuso no formato da S1). CI do head 5187e992: catraca, instalação, as 10 partes da suíte e a bateria verdes (run 47829118667); só a `bateria (espera parecer)` aguarda este parecer. `tests.test_fechar_trava_pr` rodado aqui: 19 testes, OK.

## Achados anteriores
- A1 (bloqueante): fechado. `bin/forge-fechar:581` espera o filho morto por `:579` antes do `rm -f "$trava"` (`:585`), com TERM, INT e HUP ignorados no `fim`, então o pai não sai no meio da espera. Prova: `test_term_ao_pid_com_o_filho_do_2b_num_comando_em_primeiro_plano_espera_o_filho` e a sonda S3.

## Conferido no delta
- Caminho residual sem corrida nova: com o filho vivo, a 2.ª rodada para em 4 pela trava `rodando` do pai (S3). O filho recebe o TERM pendente e sai com 143 logo depois do comando em primeiro plano; a trava só sai depois disso e o merge foi feito uma vez só.
- A marca `mesclado` não é gravada nesse caminho, porque o filho sai antes do `marcar_mesclado` (`:2604`). A rodada seguinte não mescla de novo: relê o PR, já MERGED, e segue pelo caminho idempotente (S3, 1 merge ao todo). Não há corrida, já que não sobra processo vivo com a trava solta. Não é achado.
- A espera não tem teto. Se o filho ficar preso no `gh`, o pai segura a trava, e a rodada nova para em 4 (o lado seguro). Com KILL, a trava é liberada pelo pid morto, como antes.
- `wait` num pid já colhido ou que não é filho devolve 127, e o `|| true` absorve. O `sleep` do `dormir` sai na hora.

## Sondas
- S3 · head 5187e992, gh preso em `pr merge`, TERM só ao pai, 2.ª rodada com o filho vivo e 3.ª depois (sonda_residual.py) · espera: 2.ª para em 4, um merge só · obtido: 2.ª rc=4, pai rc=143, trava ausente no fim, 1 merge, 3.ª sem merge novo

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta, o arquivo de testes do item e a sonda S3, locais e passivas.
