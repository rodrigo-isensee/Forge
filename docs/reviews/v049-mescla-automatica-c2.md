---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c2
commit: 58322a9a904a1b37c5a66a0355b5af936970996e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2724, PR 1585, 2º corte da mescla automática, RB3), revalidação da volta 1

Revalidação (R-REVIEW, H3): li só `forge-check parecer delta docs/reviews/v049-mescla-automatica-c2.md`, intervalo `b855d9de..58322a9a`. No domínio: `bin/forge-fechar` (+8 linhas de comportamento), `tests/test_fechar.py` (o `gh` falso ganha a falha da leitura do corpo), `tests/test_fechar_automatico.py` (+5 testes) e as duas specs em `tests/mutantes/` (a da volta 1, `v049-mescla-automatica-c2-2.json`, com 5 mutantes; a 1ª ajusta o trecho das rodadas).

afrouxamento real: não. O delta só acrescenta paradas no `--disparo`: rascunho antes do ready, rascunho na releitura e qualquer status de rodada diferente de `completed`. Sem a opção, o bloco novo não roda (`[ "$automatico" = 1 ]`).

## Achados
- A1 (recomendado) changelog.d/v049-mescla-automatica-c2.md:2 · o fragmento e o corpo do PR 1585 ainda dizem "rodadas em fila ou andamento" e "14 testes/14 mutantes", e omitem a parada do rascunho. pendente: o A3 do review não está em "Ficam para os próximos cortes" do corpo. Acerto o corpo no fechamento; o fragmento volta ao autor.

## Parecer
Aprovado. Os achados da rodada anterior:
- **A1 (bloqueante), rascunho depois do 3c:** fechado. `bin/forge-fechar:2852-2855` para antes do `gh pr ready` quando `automatico=1` e `pre_rascunho=true`, lido por `ler_pr_antes_do_merge` depois das esperas (`:2848`). A sonda S1 da 1ª rodada agora é o teste `test_pr_que_volta_a_rascunho_antes_do_ready_para_sem_ready_nem_merge`: para no passo 6 e não chama `gh pr ready`. Além disso, `reler_no_merge` usa o `isDraft` que antes descartava (`:2621-2622`) e cobre o PR que volta a rascunho entre o pronto e o merge (`test_pr_que_volta_a_rascunho_no_instante_do_merge_para`). As duas guardas têm mutante na spec da volta 1. A mensagem repetida nos dois pontos é aceitável, porque cada guarda tem o seu teste.
- **A2 (recomendado), título e corpo sem o ramo de falha:** fechado. `test_titulo_que_nao_se_rele_no_instante_do_merge_para` e `test_corpo_que_nao_se_rele_no_instante_do_merge_para`, com um mutante `die`→`echo` por guarda (`:2620` e `:2624`). O falso de `title,body` falha só com `falha_corpo`, sem afrouxar os outros casos.
- **A3 (recomendado), success por contexto e conta do dono:** adiado ao próximo corte pelo autor, o que a gravidade permite. O registro na lista do corpo ficou pendente (A1 acima).
- **A2 da segurança, absorvido aqui:** `awk '$3 != "completed"'` (`:2617`) fecha `waiting`, `pending` e `requested`, testados em subTest. Os dois mutantes antigos das rodadas foram reescritos para o trecho novo e seguem mortos pelos testes deles.

Tamanho (H1): o delta soma +8 linhas em `bin/forge-fechar`, e o item fica em cerca de 34 linhas de comportamento, dentro do teto e um comportamento só.

Ferramentas (citadas, sem refazer): os jobs `mutação (specs do diff)` das duas specs passaram no head, e o shellcheck está na bateria verde. À mão rodei só `tests/test_fechar_automatico.py` no clone do head: 36 testes, OK.

- ci: 58322a9a904a1b37c5a66a0355b5af936970996e verde
gh pr checks 1585 no head: todos os checks concluídos e verdes, `instalação (python 3.14)` e `suíte (python 3.12)` 1 a 10 inclusas; só `bateria (espera parecer)` está pendente, à espera do parecer.
