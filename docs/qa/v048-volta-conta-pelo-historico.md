---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-volta-conta-pelo-historico
commit: 5a77b7ada7b1448fae96f5e9c5673df49913a0e1
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 (E14.1259, volta 1 em E14.1265, volta 2 em E14.1278/E14.1285) contagem de voltas pelo Histórico

- ci: 5a77b7ada7b1448fae96f5e9c5673df49913a0e1 verde

Leitura do `gh pr checks 1127` no head `5a77b7ada7b1`: tudo `pass` (suíte 1/10 a 10/10, instalação, pareceres, passos, verificações longas, teto de pulados, árvore já provada, `bateria (espera parecer)`, `catraca (conferência)` e `catraca (espera rótulo)`); os `skipping` são jobs de push na develop. Nenhum status pendente no head, sem run cancelado nem descendente: a forma "via" não se aplica. Bateria inteira não rodada aqui.

Revalidação da volta 2, só o delta de `forge-check parecer delta` (base do delta `6d9ccfa99628`, head aprovado da volta 1): `bin/forge-check` (`voltas_da_branch`, `TETO_DO_BRIEF_SELADO`), `tests/test_volta_conta_pelo_historico.py`, os 3 JSON de mutantes e o fragmento do changelog. O resto do delta (hook conformidade, espera, ln) é de outros pedidos da branch e fora deste domínio.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O brief à mão gravado no nome de uma volta selada conta (segurança A4, S6) | SeladoSemProva.test_a_mao_no_nome_de_volta_selada_conta | sha256 do próprio fora dos selos do nome | passou (base: falha) |
| Selado acima de 1 MiB conta como volta sem ser lido (review A3) | SeladoSemProva.test_selado_acima_do_teto_conta_sem_ser_lido | teto + 1 byte | passou (base: falha) |
| Controle: selado com 1 MiB exato é lido e, sendo de outro item, fica fora | SeladoSemProva.test_selado_no_teto_e_lido | teto exato (borda) | passou (controle, passa na base) |

A borda de 1 MiB: o teste acima usa `1 MiB + 1` byte (conta, numeração 2) e o controle usa `1 MiB` exato (lido, numeração 1); as duas pontas da comparação `<=` ficam pinadas (M9 e M10 abaixo). Os testes da volta 1 seguem verdes no head.

## Vermelho antes do verde
`bin/forge-testes --vermelho 6d9ccfa9962846e4bf301db51f03ce5bebcb51ac --modulos test_volta_conta_pelo_historico`, rodado por mim:

```
vermelho: base=6d9ccfa99628 head=5a77b7ada7b1 módulos=test_volta_conta_pelo_historico (restrito por --modulos)
tests.test_volta_conta_pelo_historico.SeladoSemProva.test_a_mao_no_nome_de_volta_selada_conta · H=ok · B=falha · prova (asserção)
tests.test_volta_conta_pelo_historico.SeladoSemProva.test_selado_acima_do_teto_conta_sem_ser_lido · H=ok · B=falha · prova (asserção)
tests.test_volta_conta_pelo_historico.SeladoSemProva.test_selado_no_teto_e_lido · H=ok · B=ok · não prova (passa na base)
(os outros 13 testes: H=ok · B=ok · não prova (passa na base))
contagem: não prova (passa na base)=14; prova (asserção)=2
```

Nenhum teste cai no HEAD. O `test_selado_no_teto_e_lido` é controle declarado: passa na base porque lá não havia teto, e o que ele guarda é a borda (M10).

## Mutantes (`--base 6d9ccfa99628` onde há delta; a spec nova roda inteira)
```
v048-volta-conta-pelo-historico: M1 :5155 · M2 :5159 · M3 :5163 · M4 :5153 · M5 :5163 · M6 :5159 · M7 :5175, todos morreram
v048-volta-conta-pelo-historico-2: M8 :5159 · M9 :5157 · M10 :5157, todos morreram
v0480-g1-1-uma-volta-3 (M19 realinhado): M16 :5168 · M18 :5167 · M19 :5163 · M20 :10003 · M22 :5169, todos morreram
```
M8 (o próprio sai antes da prova do sha256), M9 (sem o teto) e M10 (`<` no lugar de `<=`) mortos pelos testes novos; M1 e M19 realinhados às linhas novas e mortos. Conferência da lista contra o diff: as linhas de guarda mudadas de `voltas_da_branch` (`arq.is_file()`, teto `<=`, prova do sha256, saída do próprio) têm mutante declarado; nenhuma sem mutante, nenhum sobrevivente.

## Bordas
Brief à mão no nome da volta selada, selado de 1 MiB exato, de 1 MiB + 1, e o selado apagado, sobrescrito, vazio, em link e de outro item (da volta 1, intactos): conferidas. Sem defeito novo.
