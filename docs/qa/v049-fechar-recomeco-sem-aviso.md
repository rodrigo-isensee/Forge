---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-recomeco-sem-aviso
commit: 020d558b86748114f3062d19b153866dc1986fc0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 forge-fechar, recomeço --trazida sem repetir o aviso de suíte (E1.2864, PR 1594, I-090)

- ci: 020d558b86748114f3062d19b153866dc1986fc0 verde

`gh pr checks 1594` no head 020d558b (headRefOid conferido): todos os checks concluídos e verdes (suíte 1/10 a 10/10, instalação, passos, pareceres, verificações longas, mutação das specs do diff, catraca); só pulam os de push na develop e `bateria (espera parecer)` espera este parecer. Suíte inteira não rodada aqui.

afrouxamento real: não. O filtro só tira do stderr do `forge-check pr` as linhas com o texto do aviso `suíte:` e só no recomeço `--trazida`; as violações (stdout) e o código de saída seguem intactos (`rc_p1` vem do filho, sem passar pelo filtro). Qualquer outra linha do stderr passa. Se o texto do aviso mudar no forge-check, o filtro deixa de casar e o aviso volta a repetir, sem esconder nada.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| No recomeço, o aviso `suíte:` não se repete, os outros avisos passam e uma linha diz que o head é o novo (com os 12 primeiros do sha) | test_recomeco_nao_repete_o_aviso_e_diz_que_o_head_e_o_novo | 2 chamadas do pr; aviso 1x, outro aviso 2x | passou |
| Recomeço sem o aviso: nada sobre o head, outros avisos passam | test_recomeco_sem_o_aviso_nao_diz_nada_do_head | ausência do aviso | passou |
| Sem recomeço: o aviso passa como sempre e sem a linha do head novo | test_sem_recomeco_o_aviso_passa_como_sempre | `trazida=0` | passou |
| Violação e código de saída não mudam (leitura do diff: `rc_p1` e `violacoes_p1` vêm do stdout e do filho) | test_fechar (116 testes, regressão do `em_fundo`) | rc do filho | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 573b5309bf609df96253ee48d3a51d433d27eb36 --modulos test_fechar_recomeco_aviso`, saída 0:
```
vermelho: base=573b5309bf60 head=020d558b8674 módulos=test_fechar_recomeco_aviso (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v049-fechar-recomeco-sem-aviso.md
contagem: não prova (passa na base)=2; prova (asserção)=1
```
Os dois que passam na base são guardas de comportamento mantido (sem o aviso; sem recomeço), não de correção.

## Mutação
5 mutantes declarados (M1 a M5), um por linha de guarda mudada no diff (`em_fundo`, `trazida`, o repasse, a linha do head novo, o filtro). Local: `bin/forge-mutante` recusou por carga da máquina (load1/nproc 1.00 acima de 0.75; nada executado). Evidência: check `mutação (specs do diff) (tests/mutantes/v049-fechar-recomeco-sem-aviso.json)` verde no head no CI. Conferi a lista contra o diff, sem guarda sem mutante.

## Execução local (afetados)
`python3 -m unittest tests.test_fechar_recomeco_aviso`: 3 testes, OK. `python3 -m unittest tests.test_fechar`: 116 testes, OK.

## Observação (não bloqueia)
O stderr do `forge-check pr` no recomeço agora só aparece ao fim de cada rodada do passo 1 (antes saía em fluxo): efeito esperado e coberto pelo desenho.
