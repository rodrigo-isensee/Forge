---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-orfa
commit: a9b9943327128090d1f3d0a6e3982a0bf214fb58
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049, trava órfã no forge-fechar (E1.780), PR 1289, rodada 1

**Afrouxa: não.** Gatilhos: controle do Forge (`bin/forge-fechar`, guarda de merge), arquivo de estado da trava em `~/.forge-contrib/run`.

Etapa E1.788. Lido: o diff `083fb382..a9b99433` inteiro (`bin/forge-fechar`, `tests/test_fechar_trava_pr.py`, `tests/mutantes/v049-fechar-trava-orfa.json`, fragmento do changelog). CI do head a9b99433: catraca, instalação e as 10 partes da suíte verdes (run 47824793574); a `bateria` espera este parecer. `tests.test_fechar_trava_pr` rodado aqui: 18 testes, OK.

## Conferido
- Passo 1: o `forge-check pr` em `em_fundo` (`bin/forge-fechar:2371`) é morto pelo `fim` (`:579`) e a trava sai; o `env` faz `exec`, então o `dorme_pid` é o do próprio filho. Provas: `test_term_e_int_ao_pid_com_o_passo_1_em_curso_soltam_a_trava`, `test_filho_do_passo_1_morto_por_erro_fatal_solta_a_trava`.
- O filho `--trazida` não herda a posse: entra com `trava_minha=""` (`:2222-2223`) e o `fim` dele não apaga a trava do pai (`:583`).
- O merge segue preso ao head conferido: `mesclar_direto` (`:1277`) com `--match-head-commit`, sem mudança no delta; a sonda S1 mostra o merge do filho com o sha conferido.
- Stdin do filho em segundo plano vira `/dev/null`: nem o `forge-check pr` nem o recomeço leem o terminal; sem efeito.

## Achados
- A1 (bloqueante) bin/forge-fechar:583 · TERM ao pai com o filho do 2b (`:1432`) num comando em 1.º plano (gh pr merge, git push): o `fim` manda TERM (`:579`), que fica pendente no filho, e apaga a trava sem esperar; o filho vivo mescla sem trava e a marca `mesclado` se perde. Na base, a trava fica (S1, S2).

## Sondas
- S1 · head a9b99433, 2b com o gh falso preso em `pr merge` e TERM só ao pid do pai (sonda_filho_vivo.py) · espera: trava presente enquanto o filho vive · obtido: trava ausente, filho vivo, `gh pr merge --match-head-commit` feito depois, trava final ausente
- S2 · a mesma sonda na base 083fb382 · espera: trava presente e `mesclado` no fim · obtido: trava presente com o filho vivo; no fim, `mesclado <pid do filho> ... 7`

## Detalhe dos achados
A1. Evidência: `bin/forge-fechar:579` (`kill "$dorme_pid"` sem `wait`) e `:583` (o `rm -f "$trava"` logo depois). O filho `--trazida` é um bash com trap de TERM; num comando em primeiro plano o trap só roda quando o comando acaba, e o pai já soltou a trava. O pai também não sai de verdade (fica no `wait "$pid_err"`, porque o filho segura os pipes do registro), mas a trava já foi. Caminho de ataque: o teto do Bash do agente manda TERM ao pid do script (o caso que o item corrige) e o agente roda o `forge-fechar` de novo na hora; a rodada nova acha a trava livre e corre em paralelo com o filho antigo no meio do merge ou do envio. Isso é o que a FECHAR-TRAVA-POR-PR proíbe; o `--match-head-commit` e a releitura do PR limitam o dano a corrida e a merge sem a marca `mesclado`, então a rodada seguinte em 24 h não para pela trava. Severidade: média (regressão do item, provada; na base o sinal esperava o filho e a trava ficava). Correção mínima: no `fim`, depois do `kill "$dorme_pid"`, `wait "$dorme_pid" 2>/dev/null || true` antes do `rm -f "$trava"` (o filho só demora o comando em primeiro plano em curso; os longos dele já rodam em `em_fundo`/`dormir`); e um teste de abuso no formato da S1 que prove a trava presente enquanto o filho vive e ausente depois que ele sai. Esforço: P. Dono: o autor do item (E1.780).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff, o arquivo de testes do item e as sondas S1 e S2 (harness `TravaPorPr` com o gh falso embrulhado), locais e passivas.
