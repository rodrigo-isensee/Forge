---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-diz-o-que-houve
commit: 1ec2586877c2d357c2cee03521a7b7f3c6124c59
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, o fechamento diz o que houve (PR 1996, E900.1020)

- ci: 1ec2586877c2d357c2cee03521a7b7f3c6124c59 verde

Lido antes dos pareceres na branch: o único check pendente era `bateria (espera parecer)`.

afrouxamento real: não. O recomeço roda a cadeia desde o passo 1 e repete pareceres, 2b, rótulo, checks e CI da base antes da segunda junção, uma vez só; o passo 6 segue conferindo estado, head, base e commit de merge; o título do PR da versão só repete regras declaradas em itens que o dono já rotulou, e o rótulo do PR da main continua sendo dele.

## Achados

- A1 (recomendado) bin/forge-fechar:1787 · Outra sessão junta o PR no rascunho, durante o `gh pr ready`: o passo 6 para com "nada foi mesclado" com o PR já MERGED. Igual na develop e no head, fora do diff. Rodar de novo, após o fetch pedido, resolve.
- A2 (recomendado) bin/forge-fechar:1913 · No recomeço, a parada do 2b por conflito diz "nenhum PR foi aberto" com o PR aberto pela própria rodada (a de patch mudado diz "nada foi enviado nem aberto"). Texto anterior ao diff, alcançado agora por um caminho novo.

## Teste de negócio
Não nos dois (mensagem de ferramenta do time; não muda tela ou API de produto, acesso, dado pessoal nem regra de cálculo). Severidade: A1 média, A2 baixa; cada um vira cartão.

## Critério → teste → resultado
Os cinco consertos e a busca sem refspec; "lado a lado" é a mesma cena no código da develop e no do head, com repositório, remoto e `gh` descartáveis.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Base anda na junção: confere de novo e junta o head novo | `BaseAndaNaJuncao` e cenas QA 1 a 6 | teto de 1 repetição | passou |
| PR juntado por outra sessão: 6a e 6b não negam a junção | `MescladoPorOutraSessao` e cenas QA 7 a 11 | estado ilegível, outro head | passou; ver A1 |
| Ensaio para onde a rodada real para pelo patch; o log só cita head enviado | `EnsaioELogDo2b` e cena QA 12 | envio recusado, leitura que falha | passou |
| Parecer conferido já corrigido não é avisado | `ParecerCorrigido` e cenas QA 13 a 15 | correção errada ou inexistente | passou |
| PR da versão leva no título as regras dos itens | `TituloDaMain` | sem item, sem leitura, sem repetir ID | passou |
| 2b e 6a pedem a busca que resolve sem o refspec padrão | `BuscaSemRefspecNaRodadaReal` | clone sem refspec | passou |
| Fechamento comum sai igual | cenas QA 16 a 20 | rascunho, ensaio, base já andada | passou |

## Cenários e resultado real

Módulo no head: `python3 -m unittest tests.test_fechar_diz_o_que_houve`: 29 testes, OK. A suíte inteira não foi rodada aqui: vale o CI do head.

| Cena | Develop | Head |
|---|---|---|
| 1. base anda uma vez | rc 1, "o merge falhou" | rc 0, traz a base, junta o head novo |
| 2. o mesmo com rascunho | rc 1 | rc 0, um só `gh pr ready` |
| 3. base anda duas vezes | rc 1 | rc 1 no teto, duas tentativas, nenhuma junção |
| 4. branch fora de `melhoria/` | rc 1 | rc 0, repete sem trazer a base (E8) |
| 5. ensaio | rc 0, sem junção | rc 0, sem junção |
| 6. lote com a base andando no primeiro item | rc 1, lote parado | rc 0, o recomeço passa pelo lote (o `gh` falso tem um estado só para os dois PRs: o segundo item não prova a junção dele) |
| 7. outra sessão junta nos checks do passo 4 | diz "a develop andou" e segue | diz "já consta MERGED por outra sessão" |
| 8. junta na leitura do CI da base (6b) | rc 0 | rc 0 |
| 9. junta na releitura dos check-runs do passo 6 | rc 0 | rc 0 |
| 10. junta na leitura do estado de merge ou no `gh pr ready` | rc 1, "nada foi mesclado" | igual (A1) |
| 11. junta no próprio `gh pr merge` | rc 0 | rc 0 |
| 12. base nova na repetição com conflito ou patch mudado | não há repetição | para no 2b sem segunda junção (A2) |
| 13. correção que aponta commit sem o blob | avisa | avisa |
| 14. correção com commit que não existe | avisa | avisa |
| 15. correção certa | avisa | não avisa |
| 16 a 20. comum, ensaio, base já andada, ensaio com base andada, rascunho | referência | mesmo rc e mesmas escritas no `gh`; stderr igual; no stdout só mudam o nome do log e, com a base andada, a ordem da linha "pareceres de X valem para Y", agora depois do envio |

A frase "Base branch was modified" vem do `gh` falso; não foi provocada no GitHub.

## Vermelho antes do verde

`bin/forge-testes --vermelho 9466a76067c313ab4ec8d372e86dee2078be8bea --modulos test_fechar_diz_o_que_houve`

```
vermelho: base=9466a76067c3 head=1ec2586877c2 módulos=test_fechar_diz_o_que_houve (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-diz-o-que-houve.md
contagem: não prova (passa na base)=9; prova (asserção)=19; prova (exceção)=1
```

Os nove que passam na base guardam o que não devia mudar. Rodado como root.

## Mutação

Pelo brief, a mutação é a do CI: os jobs `mutação (specs do diff)` das nove specs do diff concluíram com `pass` no head. `bin/forge-mutante --cobertura --base 9466a76067c313ab4ec8d372e86dee2078be8bea`: rc 0; toda linha de guarda mudada em `bin/forge-fechar` aparece como `coberta`; as linhas `texto sem mutante` são atribuição, mensagem, chamada ou opção interna. Conferi a lista contra o diff: nenhuma guarda sem mutante.
