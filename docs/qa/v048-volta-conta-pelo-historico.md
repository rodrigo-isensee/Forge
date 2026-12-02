---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-volta-conta-pelo-historico
commit: 6d9ccfa9962846e4bf301db51f03ce5bebcb51ac
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 (E14.1259, volta 1 em E14.1265) contagem de voltas pelo Histórico

- ci: 6d9ccfa9962846e4bf301db51f03ce5bebcb51ac verde

Leitura do `gh pr checks 1127` no head: tudo verde (suíte 1/10 a 10/10, instalação, pareceres, passos, verificações longas, teto de pulados, árvore já provada), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que no momento da leitura também constavam `pass`; nada pendente, sem run cancelado nem descendente, então a forma "via" não se aplica. Bateria inteira não rodada aqui.

Revalidação da volta 1, só o delta (`forge-check parecer delta`: `bin/forge-check`, os 3 JSON de mutantes, `tests/test_brief_volta_selada.py`, `tests/test_volta_conta_pelo_historico.py`, fragmento do changelog). Base do delta: `dbc64774a98d` (head aprovado na rodada 1).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Selado sobrescrito com texto qualquer conta como volta (review A1, S1) | SeladoSemProva.test_sobrescrita_com_qualquer_texto_conta_como_volta | sha256 fora do selo | passou (base: falha) |
| Selado sem `Volta-de:` ou vazio (0 bytes) conta (segurança S1) | SeladoSemProva.test_volta_sem_volta_de_ou_vazia_conta | vazio, sem campo | passou (base: falha) |
| Selado trocado por link simbólico conta (segurança S2) | SeladoSemProva.test_volta_trocada_por_link_conta | link simbólico | passou (base: falha) |
| Link para o brief conferido não sai da contagem (segurança S4) | SeladoSemProva.test_link_para_o_proprio_nao_sai_da_contagem | link para o próprio | passou (base: falha) |
| Selado de outro item sumido: a numeração subida diz a saída (review A2, S2) | SeladoSemProva.test_selado_de_outro_item_apagado_diz_a_saida | falha fechada com saída escrita | passou (base: falha) |
| Controle: restaurado o selado, volta 1 e conferência sem recusa | SeladoSemProva.test_selado_de_outro_item_restaurado_sai_do_impasse | saída do impasse | passou (controle, passa na base) |
| Controle: numeração à mão sem selado sumido mantém o Corrigir antigo | SeladoSemProva.test_numeracao_a_mao_sem_selado_sumido_manda_gerar | sem selado sumido | passou (controle, passa na base) |
| Valor trocado "já tem volta" para "volta 2" (selo com outro sha) | test_brief_volta_selada.VoltaSelada.test_selo_com_outro_sha_nao_vale | sha fora do selo | passou (base: falha) |
| Valor trocado "já tem volta" para "volta 2" (selado editado em 1 byte) | test_brief_volta_selada.VoltaSelada.test_volta_selada_editada_segue_contando | 1 byte editado | passou (base: falha) |

Os 7 testes novos: 5 de abuso vermelhos na base pela asserção, 2 de controle que passam na base, como declarado. A troca de valor nos 2 testes antigos é coerente com a regra nova (selado cujo sha256 não está nos selos conta como volta sem ser lido, em vez de ser lido e virar sucessor): o contador sobe a 2, o que continua falha fechada (a contagem nunca baixa); não afrouxa a guarda, e os dois caem na base (B=falha).

## Vermelho antes do verde
`bin/forge-testes --vermelho dbc64774a98dbad11bac89523b9b874b89d0a895 --modulos test_volta_conta_pelo_historico,test_brief_volta_selada`, rodado por mim:

```
vermelho: base=dbc64774a98d head=6d9ccfa99628 módulos=test_volta_conta_pelo_historico,test_brief_volta_selada (restrito por --modulos)
tests.test_brief_volta_selada.VoltaSelada.test_selo_com_outro_sha_nao_vale · H=ok · B=falha · prova (asserção)
tests.test_brief_volta_selada.VoltaSelada.test_volta_selada_editada_segue_contando · H=ok · B=falha · prova (asserção)
tests.test_volta_conta_pelo_historico.SeladoSemProva.test_link_para_o_proprio_nao_sai_da_contagem · H=ok · B=falha · prova (asserção)
tests.test_volta_conta_pelo_historico.SeladoSemProva.test_selado_de_outro_item_apagado_diz_a_saida · H=ok · B=falha · prova (asserção)
tests.test_volta_conta_pelo_historico.SeladoSemProva.test_sobrescrita_com_qualquer_texto_conta_como_volta · H=ok · B=falha · prova (asserção)
tests.test_volta_conta_pelo_historico.SeladoSemProva.test_volta_sem_volta_de_ou_vazia_conta · H=ok · B=falha · prova (asserção)
tests.test_volta_conta_pelo_historico.SeladoSemProva.test_volta_trocada_por_link_conta · H=ok · B=falha · prova (asserção)
(os 2 controles SeladoSemProva e os 15 testes herdados: H=ok · B=ok · não prova (passa na base))
contagem: não prova (passa na base)=17; prova (asserção)=7
```

Nenhum teste cai no HEAD (H=ok em todos).

## Mutantes (`--base dbc64774a98d`, uma chamada por spec: pedidos diferentes não se misturam)
```
v048-volta-conta-pelo-historico: M1 :5154 · M2 :5155 · M3 :5152 · M4 :5150 · M5 :5152 · M6 :5155 · M7 :5169, todos morreram
v048-volta-selada (realinhado): M1 :5136 · M2 :5149 · M4 :5155 · M5 :5209 · M6 :5393 · M7 :5384, todos morreram
v0480-g1-1-uma-volta-3 (realinhado): M16 :5162 · M18 :5161 · M19 :5151 · M20 :9997 · M22 :5163, todos morreram
```
Os M5 a M7 novos (link simbólico, sha fora dos selos, saída da numeração) e os realinhados morreram, nenhum sobrevivente.

Cobertura (`bin/forge-mutante --cobertura --base dbc64774a98d`): as linhas de guarda mudadas 5152, 5154, 5155 e 5169 constam cobertas por mutante declarado; nenhuma sem mutante.

## Bordas
Sobrescrita com texto qualquer, arquivo vazio, sem `Volta-de:`, link simbólico no lugar do selado, link para o próprio brief, selado de outro item sumido e restaurado: todas conferidas. Sem defeito novo.
