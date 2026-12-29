---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-recusa
commit: 9156190062889b19edc192842ccc6fe6242703e3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, a recusa da abertura de PR diz o remédio (PR 1967)

- ci: 9156190062889b19edc192842ccc6fe6242703e3 verde

afrouxamento real: não. As condições de recusa e de aceite não mudaram: o diff em `bin/forge-abrir-pr` só acrescenta texto às faltas e a contagem usada nesse texto. Nos ensaios, código de saída, número de linhas e chamadas ao `gh` foram iguais antes e depois. As duas asserções alteradas em `tests/test_forge_abrir_pr.py` seguem comparando a linha inteira.

## Plano e escopo
Diff contra a base `8b7f3646e20b671f91674719b06eec331c6732d7`: a ferramenta, o fragmento de changelog, a spec de mutantes, o módulo novo de teste e duas asserções no módulo antigo.

## Critério → teste → resultado
| Critério (E900.838) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teste removido diz o remédio | ensaio antes/depois; `test_abrir_pr_recusa` | teste fora do brief que o HEAD não tem | passou |
| Teste renomeado diz o remédio | ensaio antes/depois | o nome velho é cobrado, o novo é aceito | passou |
| Oráculo mantém o texto próprio | ensaio antes/depois, oráculo novo e removido | oráculo não recebe o remédio do teste que saiu | passou |
| Teste alterado segue aceito | ensaio antes/depois | teste presente no HEAD | passou |
| Lista fora do UTF-8 diz quantos faltam | ensaio com 1, 5, 6 e 40 arquivos | 5 (sem sufixo), 6 (mais 1) | passou |
| Os 3 testes do autor falham na base | `forge-testes --vermelho` | n/a | passou |

## Cenários e resultado real
Ensaios em repositórios descartáveis, com origin local e o `gh` dublê das fixtures dos testes, a ferramenta da base contra a do head.

| Caso | Saída antes e depois | Texto antes | Texto depois |
|---|---|---|---|
| teste removido | 1 e 1 | `fora da linha arquivos: do brief` | o mesmo, mais `; o teste saiu ou mudou de nome: devolva-o ou peça um brief selado que declare este nome` |
| teste renomeado | 1 e 1 | idem, no nome velho | idem ao removido, no nome velho |
| oráculo novo | 1 e 1 | remédio do oráculo | igual |
| oráculo removido | 1 e 1 | remédio do oráculo | igual |
| teste alterado | 0 e 0 | sem falta | igual |
| fora do UTF-8, 1 arquivo | 1 e 1 | 1 nome | igual |
| fora do UTF-8, 5 arquivos | 1 e 1 | 5 nomes | igual |
| fora do UTF-8, 6 arquivos | 1 e 1 | 5 nomes | 5 nomes e `(e mais 1)` |
| fora do UTF-8, 40 arquivos | 1 e 1 | 5 nomes | 5 nomes e `(e mais 35)` |

A frase `o teste saiu ou mudou de nome` não alcança teste presente no HEAD: `realinhado_do_declarado` (`bin/forge-check`) aceita todo `tests/test_*.py` do HEAD que não seja oráculo, e o oráculo não casa o padrão dos sempre aceitos.

## Vermelho antes do verde
`bin/forge-testes --vermelho 8b7f3646e20b671f91674719b06eec331c6732d7 --modulos test_abrir_pr_recusa`:

```
vermelho: base=8b7f3646e20b head=915619006288 módulos=test_abrir_pr_recusa (restrito por --modulos)
revertidos à base: bin/forge-abrir-pr, changelog.d/v052-abrir-pr-recusa.md
mantidos no HEAD: tests/mutantes/v052-abrir-pr-recusa.json, tests/test_abrir_pr_recusa.py, tests/test_forge_abrir_pr.py
tests.test_abrir_pr_recusa.Recusa.test_lista_fora_do_utf8_diz_quantos_ficaram_de_fora · H=ok · B=falha · prova (asserção)
tests.test_abrir_pr_recusa.Recusa.test_nome_de_teste_hostil_sai_escapado_numa_linha · H=ok · B=falha · prova (asserção)
tests.test_abrir_pr_recusa.Recusa.test_nome_hostil_fora_do_utf8_sai_escapado_numa_linha · H=ok · B=ok · não prova (passa na base)
tests.test_abrir_pr_recusa.Recusa.test_so_o_teste_ganha_o_remedio · H=ok · B=ok · não prova (passa na base)
tests.test_abrir_pr_recusa.Recusa.test_teste_que_saiu_declarado_no_brief_segue_aceito · H=ok · B=ok · não prova (passa na base)
tests.test_abrir_pr_recusa.Recusa.test_teste_que_saiu_ou_mudou_de_nome_diz_o_remedio · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=3; prova (asserção)=3
```

Os três que passam na base guardam o que não devia mudar.

## Mutação
Pelo brief, a mutação é a do CI: o check `mutação (specs do diff)` da spec `tests/mutantes/v052-abrir-pr-recusa.json` concluiu verde no head. `bin/forge-mutante` não foi rodado à mão. `forge-mutante --cobertura --base 8b7f3646e20b671f91674719b06eec331c6732d7` lista as duas condições mudadas de `bin/forge-abrir-pr` (linhas 163 e 247) como cobertas.
