---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-paralelo-sem-quebra
commit: c158e0f1dcabc3ebd159a2ace0bc32af484d30a2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049 (selo em paralelo sem quebra, revalidação, E1.2910)

Escopo: PR 1581, segunda rodada (H3), só o delta desde o parecer anterior (19751a22, que revisou 0ecd1b59). Delta lido: `forge-check parecer delta docs/reviews/v049-selo-paralelo-sem-quebra.md`, intervalo 0ecd1b59..41bd2856 sem o que veio da base; no domínio, `bin/forge-check`, `bin/forge-testes`, `tests/test_selo_paralelo.py` e as specs de `tests/mutantes/` (v048-proximo-etapa-4-digitos, v049-selo-paralelo-sem-quebra-2, -5 e -6). O código novo é só o commit c158e0f1; o merge da develop 643a5232 fica fora do escopo, e 662b377a e 41bd2856 só mexem no parecer da segurança (`git diff --stat c158e0f1 41bd2856`: 1 arquivo, `docs/security/`).

- ci: c158e0f1dcabc3ebd159a2ace0bc32af484d30a2 verde
- run 50424092358 (CI, pull_request, headSha c158e0f1, success): suíte 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados e a mutação das sete specs do diff; o head 41bd2856 (run 50480687569) também verde. A `catraca` falha só por R-CONFORMIDADE (rótulo `afrouxa-regra` depois do último push), como na 1.ª rodada
- à mão: `python3 -m unittest tests.test_selo_paralelo` no c158e0f1, rc 0, 36 testes (31 da 1.ª rodada mais os 5 novos); mutação não rerrodada (a do CI cobre as specs -5 e -6 novas)

afrouxamento real: sim (o mesmo da 1.ª rodada: R-BRIEF, corte M16, DECISÃO DO DONO de 16/12 10:17, opção D; o delta não afrouxa nada a mais: o id com dígito não ASCII segue reprovando no corte, como na base)

tamanho: código 209 linhas (`bin/forge-check` +159/-49, `bin/forge-testes` +1), acima do teto de 150 (H1). O PR traz `teto: excedido, 209 linhas, ...` e o `pr-texto` da catraca aceitou a exceção. Aceito o motivo: os dois consertos de bloqueante da segurança sozinhos já passam do teto com as 132 linhas da entrega, e tirá-los deixa o parecer de segurança reprovado.

## Achados
- A3 (recomendado) docs/regras/R-BRIEF.md:16 · segue da 1.ª rodada sem mudança: o texto da regra não diz que o selo completa o Fora gerado com a etapa nova de outro papel; a exceção decidida pelo dono deve entrar na fonte da regra (fora do `arquivos:` do autor; cabe ao Jarvis, vira cartão).

## Sondas

## Parecer
Aprovado. Os itens do delta, conferidos contra o c158e0f1:
- A1 (review): a paridade ASCII chegou ao item de Escopo (`ler_pedido_brief`, `bin/forge-check:9197`), ao `ordem_do_id`, ao `ETAPA_APONTADA`, ao `ID_DE_ETAPA_ARQUIVADA`, ao `ETAPA_DE_UMA_LINHA`, ao `ITEM_DO_PROXIMO` e ao `ETAPA_DO_BRIEF`. O `\d` que sobra em `ETAPA_QUALQUER_DIGITO` e `ITEM_QUALQUER_DIGITO` é de propósito: só acha o id não ASCII para reprovar. O `int()` só recebe 0-9. O teste `test_item_de_escopo_com_digito_unicode_nao_sobrescreve` trava o caso da sonda da 1.ª rodada (`E٣.` contra `E3.`).
- A2 (review): `regravar_arquivo` (`bin/forge-check:12660`) apaga o temporário quando a escrita, o `chmod` ou a troca falham, e propaga o erro. O prefixo agora é `.regravar-`, sem resto de `.selar-` em `bin/`, `hooks/` nem `tests/`. `test_regravar_que_falha_nao_deixa_temporario` cobre o caso. O `flush` explícito antes do `fstat` evita que o `close` do `with` escreva depois do `try`.
- A1 (segurança): `o_que_o_selo_le` (`bin/forge-check:12715`) compara sob a trava o pedido sem o Histórico, a presença do `## Histórico`, as decisões do dono e as menções da frase do texto inteiro. Com isso, a decisão gravada no Histórico durante o selo reprova (`test_decisao_no_historico_durante_o_selo_reprova`). É o mesmo leitor dos dois lados da comparação.
- A2 (segurança): o id com dígito não ASCII fica fora de etapas e escopo, mas não some. `nao_ascii` (`bin/forge-check:9209`) o leva ao `conferir_corte` (`:9409`), que reprova, também no pedido sem ids válidos (`test_etapa_com_digito_unicode_do_destino_reprova`).
- A3 (segurança): `briefs_selados` (`:12810`) pula o selo antigo do mesmo nome pelo `ultimo_selo`, como o hook (`test_selo_antigo_nao_conta_na_entrega`).
- As guardas novas e mudadas têm mutante declarado nas specs -5 e -6, e a spec v048 foi ajustada ao `[0-9]`. Todas verdes no CI.

O commit é um só, Conventional Commits em português, e a mensagem lista cada achado consertado. O A3 da 1.ª rodada é o único recomendado aberto e vira cartão depois do merge.
