---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selo-paralelo-sem-quebra
commit: c158e0f1dcabc3ebd159a2ace0bc32af484d30a2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049 (selo em paralelo sem quebra, PR 1581, E1.2909)

Revalidação por delta. Li `forge-check parecer delta` (0ecd1b59..c158e0f1, domínio: `bin/forge-check` e `bin/forge-testes`). O que veio da develop pelo merge 643a5232 (a leitura única do `parecer conferido`, #1589) não é escopo deste parecer. O fix é o commit c158e0f1. A rodada anterior fica no git.

Gatilhos: controles-do-forge (`brief selar`, corte M16, releitura do pedido sob a trava).

Afrouxamento real: sim. É o mesmo da rodada anterior: o corte M16 deixa de reprovar a etapa de outro papel acrescentada depois do `gerar`, coberto pela DECISÃO DO DONO de 2026-12-16 10:17 (opção D), e o PR tem o rótulo `afrouxa-regra`. O delta não afrouxa nada: o A2 fecha mais que a base, porque o id não ASCII agora reprova seja qual for o papel.

- ci: c158e0f1dcabc3ebd159a2ace0bc32af484d30a2 verde (fora `catraca`, `catraca (conferência)` e `bateria (espera parecer)`, que esperam o parecer; suíte 1/10 a 10/10, mutação das 7 specs, bateria, instalação e teto de pulados verdes)

## Gatilhos
Gatilhos: controles-do-forge

## Estado dos achados anteriores
- A1 (bloqueante): corrigido. `o_que_o_selo_le` (`bin/forge-check:12715`) compara, sob a trava (`:12793`), o texto sem o Histórico, a presença do `## Histórico`, as `linhas_de_decisao` e as `mencoes_da_frase` do texto inteiro. Teste: `test_decisao_no_historico_durante_o_selo_reprova` (casos `dec_hist`, `sem_hist` e `nota`).
- A2 (bloqueante): corrigido. `ler_pedido_brief` recolhe em `nao_ascii` a etapa e o item de escopo com dígito fora de 0-9 (`:9209`), e `conferir_corte` reprova cada um (`:9409`), também no pedido sem id ASCII. A paridade `[0-9]` chegou a `:9197`, `:9230`, `:9702`, `:9840`, `:9842`, `:10025` e `:10028`. Testes: `test_etapa_com_digito_unicode_do_destino_reprova` e `test_item_de_escopo_com_digito_unicode_nao_sobrescreve`.
- A3 (recomendado): corrigido. `briefs_selados` (`:12815`) pula o sha que não é o `ultimo_selo` do nome.

## Sondas da revalidação
- S1 (no head): o `test_decisao_no_historico_durante_o_selo_reprova` passa com `o pedido mudou durante o selo`. No `o_que_o_selo_le` direto: decisão no Histórico reprova, menção da frase no Histórico reprova, Histórico removido reprova e outro selo no Histórico passa.
- S2 (no head): `conferir_corte` (destino o agente de back-end do pacote de stack, Cobre E1.3) reprova `id de etapa com dígito não ASCII` com etapa em arábico-índico, em largura total, mista (`E1.5` seguido de dígito arábico), em devanágari de outro papel e com item de escopo `E` seguido de dígito arábico. O pedido só ASCII não reprova.

Rodei o `tests/test_selo_paralelo.py` (36 testes, OK). A suíte inteira fica com o CI do head. A troca de `regravar_brief` para `regravar_arquivo`, que agora apaga o temporário na falha, não abre caminho novo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do código, `git`, `gh pr checks` e sondas locais no scratchpad. Não usei varredura de segredos nem de dependências: o delta não toca nenhuma das duas.
