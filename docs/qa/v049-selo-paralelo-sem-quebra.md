---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selo-paralelo-sem-quebra
commit: c158e0f1dcabc3ebd159a2ace0bc32af484d30a2
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049 selo em paralelo sem quebra (revalidação, E1.2911)

- ci: c158e0f1dcabc3ebd159a2ace0bc32af484d30a2 verde

Revalidação do parecer anterior (head 0ecd1b59, aprovado), que ficou desatualizado porque `bin/forge-check` mudou depois dele. Escopo: só o delta de código e teste do commit c158e0f1 (consertos A1 e A2 do review e A1 a A3 da segurança), sobre o merge da develop 643a5232, que fica fora. Os commits depois dele (pareceres de segurança e review) só trazem documento. O `forge-check parecer delta` listou ainda `bin/forge-testes` (sem mudança neste commit) e `tests/mutantes/v048-proximo-etapa-4-digitos.json` (troca de `\d` por `[0-9]`, coberta abaixo).

afrouxamento real: sim. É o da entrega inteira, já declarado no parecer anterior (o selo completa o Fora com etapa nova de outro papel; decisão do dono de 16/12, opção D, rótulo `afrouxa-regra`). O delta em si só aperta: id com dígito não ASCII passa a reprovar no corte, a releitura do selo confere mais, o selo antigo do mesmo nome deixa de valer na entrega.

## Critério → teste → resultado (delta)

| Critério | Teste (`tests/test_selo_paralelo.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| S1 (segurança A1): decisão do dono gravada no Histórico durante o selo reprova | `Selo.test_decisao_no_historico_durante_o_selo_reprova` (3 casos: decisão no Histórico, Histórico sumido, nota fora do Histórico) | decisão e menção da frase do pedido inteiro; presença do `## Histórico` | passou; falha na base (asserção) |
| S2 (segurança A2): etapa com dígito não ASCII reprova no corte, sem virar etapa; só ela no pedido não vira "não verificável" | `Completar.test_etapa_com_digito_unicode_do_destino_reprova` | `E1.٤` fora de 0-9; pedido sem id ASCII; pedido sem ids segue "não verificável" | passou; falha na base (asserção) |
| A1 (review): item `E٣.` não sobrescreve o `E3.` real e reprova | `Completar.test_item_de_escopo_com_digito_unicode_nao_sobrescreve` | item de escopo com dígito Unicode | passou; falha na base (asserção) |
| A2 (review): escrita ou troca que falha apaga o temporário e não muda o pedido | `EscritaDoPedido.test_regravar_que_falha_nao_deixa_temporario` (falha na escrita e na troca) | pasta sem sobra além do pedido | passou; falha na base (API ausente) |
| A3 (segurança): selo antigo do mesmo nome não conta na entrega | `SeloDoHook.test_selo_antigo_nao_conta_na_entrega` | conteúdo do selo antigo posto de volta | passou; falha na base (asserção) |
| `Cobre:` e `--item` só com 0-9 | spec `tests/mutantes/v048-proximo-etapa-4-digitos.json` (2 mutantes) | dígito ASCII em `ETAPA_DO_BRIEF` e `ITEM_DO_PROXIMO` | morreram |

## Cenários e resultado real

- CI: no `commit:` c158e0f1, os check-runs estão verdes: `bateria (passos)`, `(pareceres)`, `(python 3.14)`, `(suíte verde, falta parecer)`, `(verificações longas)`, instalação, as 10 partes da suíte, teto de pulados e árvore já provada. Falham `catraca` e `catraca (conferência)` só por falta do rótulo `afrouxa-regra` do dono (mudança em `bin/forge-check`, R-CONFORMIDADE): pendente do dono, não é defeito. Suíte não rerrodada (PARECER-LE-O-CI).
- Módulo à mão, no head 6af0bfda (só pareceres sobre c158e0f1): `python3 -m unittest tests.test_selo_paralelo`: `Ran 36 tests in 18.782s`, `OK` (eram 31).
- Vermelho antes do verde: `bin/forge-testes --vermelho 643a5232 --modulos test_selo_paralelo`, rc=0, abre com `vermelho: base=643a52320145 head=6af0bfda61d2 módulos=test_selo_paralelo (restrito por --modulos)` e fecha com `contagem: não prova (passa na base)=30; prova (API ausente)=2; prova (asserção)=4`. Provam os 5 testes novos da tabela (4 por asserção, 1 por API ausente: `regravar_arquivo`) e `test_anotar_nao_perde_selo_concorrente`, adaptado ao novo nome (API ausente). Os 30 que passam na base são de guarda anterior e só confirmam que ela não afrouxou.
- Mutantes: `bin/forge-mutante --cobertura --base 643a5232` não lista linha de guarda mudada sem mutante (só `coberta · … declarado, não provado` e `spec editada`). Rodei as 4 specs do delta (`v049-selo-paralelo-sem-quebra-2`, `-5`, `-6` e `v048-proximo-etapa-4-digitos`) com `--processos 2`: 24 mutantes, todos `morreu`, rc=0, nenhum sobrevivente nem sem veredito. Guardas provadas: releitura do selo (`bin/forge-check:12793`, `12718`, `12719`), temporário apagado na falha (`12671`, `12677`), `ultimo_selo` na entrega (`12815`), id não ASCII no leitor e no corte (`9209`, `9210`, `9412`, `9420`), `[0-9]` no `proximo` (`10028`).
- Carga (sem PSI no cgroup, `cpu.stat`): antes do bloco de mutantes `usage_usec 1958835082`, `nr_throttled 351`; depois `usage_usec 2376440849`, `nr_throttled 1381`. A 1.ª tentativa saiu sem veredito por carga do nó (`load1/nproc 1.00`, teto 0.75); a 2.ª rodou com folga lida pelo `forge-mutante`.

## Riscos e pendências

- O catraca segue vermelho até o rótulo `afrouxa-regra` do dono, aplicado depois do último push.
