---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-mutante-removido
commit: cf773ffdb3201833f056fb211a7efb906df8e69b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: catraca acusa o mutante retirado (v049, E1.4279, PR 1897)

Revalidação do parecer sobre `c5f08ffb70d9d69d742ed74e53ee455ca397ca8a`. Julgado só o delta: `tests/catraca.py` (o que conta como cobertura e o reuso da leitura das specs), 4 testes novos e as duas specs de mutantes. A aprovação anterior não tinha pego o caso da troca só encostada, que o review e a segurança reprovaram.

- ci: cf773ffdb3201833f056fb211a7efb906df8e69b verde
`gh pr checks 1897`: todos concluídos e verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Suíte (10 partes) e mutação são as do CI.

afrouxamento real: não. Contra a base, a regra só acrescenta recusa. Contra o head anterior, a cobertura nova é um subconjunto da antiga: a sobreposição passou a ser estrita entre faixas não vazias, e o mesmo trecho só cobre se o par for novo. O reuso da leitura das specs não muda veredito. O rótulo é pelo caminho protegido `tests/catraca.py`.

## Achados
- A1 (recomendado) tests/catraca.py:1251 · guarda que vai intacta para outro arquivo perde o mutante sem acusação, porque o trecho só é procurado no arquivo antigo. Segue aberto, agora declarado nos limites do PR.
- A2 (recomendado) tests/catraca.py:1208 · um mutante largo, que troca duas guardas de uma vez, cobre os dois retirados e a prova de cada uma some. Segue aberto, agora declarado nos limites do PR.
- A3 (recomendado) tests/catraca.py:1208 · sai o mutante de uma guarda e o da vizinha, de mesmo trecho, só tem o `para` retocado: o par é novo e cobre a retirada. Reproduzido; cabe no limite declarado da substituta e aparece no diff da spec.

## Critério → teste → resultado
MR é a classe `tests.test_catraca.MutanteRemovido`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| troca só encostada, da guarda vizinha, não cobre (caso do review e da segurança) | MR `troca_so_encostada_na_da_guarda_vizinha_nao_cobre` | faixas que se tocam | passou (barra) |
| mesmo trecho que já estava na base, em outro ponto, não cobre (caso da segurança) | MR `mesmo_trecho_com_a_troca_em_outra_guarda_que_ja_estava_na_base_nao_cobre` | vizinha na mesma spec, em outra do diff e fora dele | passou (barra) |
| inserção legítima no mesmo ponto passa e a distante barra | MR `insercao_encostada_na_troca_do_mesmo_ponto_cobre_e_a_distante_nao` | faixa vazia dos dois lados | passou |
| specs fora do diff lidas uma vez por arquivo | MR `specs_fora_do_diff_sao_lidas_uma_vez_por_arquivo` | vários mutantes descobertos | passou |
| substituta legítima no mesmo ponto passa | sonda própria | mesmo trecho, `para` novo | passou |
| mensagem diz qual mutante falta e o próximo passo | sondas com specs reais | n/a | passou |

## Cenários e resultado real

### Specs reais do repositório
Em clone descartável, retirei um mutante por vez com o código igual e chamei `regra_mutante_removido` do head anterior e do novo.

| Spec | Guarda do mutante retirado | c5f08ffb | cf773ffd |
|---|---|---|---|
| `t6t3-mensagem.json` | o worktree tem de ser absoluto | nenhuma violação | barra |
| `lote-l08-e19.json` | o tipo vem do brief | nenhuma violação | barra |
| `est-m12-atributos.json` | o valor recusa ponto e vírgula | nenhuma violação | barra |
| `conferente-inconsistente.json` | o nome do destino, sem travessia | nenhuma violação | barra |
| `mp1311-pre-envio-fabrica.json` | testes afetados só no código | nenhuma violação | barra |

### Mensagem observada
```
R-QA: mutante retirado com o trecho ainda no código: tests/mutantes/conferente-inconsistente.json <id> (bin/forge-check). Por quê: (...). Corrigir: devolva o mutante ou declare outro no mesmo ponto do arquivo, ou declare `R-QA` no `[afrouxa-regra: ...]` do título e peça o rótulo ao dono (docs/regras/R-QA.md)
```
Traz a spec, o identificador do mutante, o arquivo e a saída.

### Classe da regra e vermelho antes do verde
MR no head: `Ran 26 tests in 27.530s`, `OK`.

`forge-testes --vermelho c5f08ffb70d9d69d742ed74e53ee455ca397ca8a --modulos test_catraca.MutanteRemovido`
```
vermelho: base=c5f08ffb70d9 head=cf773ffdb320 módulos=test_catraca.MutanteRemovido (restrito por --modulos)
..._mesmo_trecho_com_a_troca_em_outra_guarda_que_ja_estava_na_base_nao_cobre · H=ok · B=falha · prova (asserção)
..._specs_fora_do_diff_sao_lidas_uma_vez_por_arquivo · H=ok · B=falha · prova (asserção)
..._troca_so_encostada_na_da_guarda_vizinha_nao_cobre · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=23; prova (asserção)=3
```
O quarto teste novo (inserção legítima) passa também no head anterior, como deve: guarda o caso que tem de continuar passando. Contra a base `28756934c2ee1297a40d05eae43ea6ee6d75dcc9`: `não prova (passa na base)=7; prova (API ausente)=2; prova (asserção)=17`.

### Mutação
`bin/forge-mutante --cobertura --base c5f08ffb70d9d69d742ed74e53ee455ca397ca8a`: as cinco condições mudadas saíram `coberta`, rc=0.

Rodada: a do CI (jobs `mutação (specs do diff)` das duas specs, rev=7e401f9d1e0dc7a14d19a98f40a55c38c2e67aac, merge deste head na develop). Os 26 mutantes declarados saíram `morreu`, sem sobrevivente e sem rodada sem veredito; três morrem por erro do teste declarado, com o controle verde.

### Não verificado
- Não repeti a medida de falso positivo sobre os merges antigos, que o corpo do PR declara.
- Carga no cgroup (`cpu.stat`): usage_usec 79320330732 antes da rodada da classe e 80018114755 depois dela e dos vermelhos. Máquina com limitação de CPU; não há medida de velocidade neste parecer.
