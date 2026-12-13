---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-cobertura-por-operando
commit: fb05c21e10df2375997a3cb21324c550771f7870
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 (PR 1391, P1b: cobertura por operando de and/or com as travas, E1.1438)

- ci: fb05c21e10df2375997a3cb21324c550771f7870 verde

`gh pr checks 1391` no head: todos os checks concluídos e verdes (suíte 3.12 partes 1 a 10, instalação 3.14, catraca e conferência, teto de pulados, verificações longas), fora `bateria (espera parecer)`, que só espera este parecer. Suíte e mutação não foram rerrodadas aqui: a suíte é a do CI; a mutação oficial é a de `/root/.forge-contrib/mutante-1391-a.log` e `-b.log`.

## Achados
- A1 (recomendado) tests/mutantes/v049-cobertura-por-operando.json:50 · OP5 guarda o padrão `cache=None` de `casa` com um teste de fachada de outro foco; um teste direto (`casa` sem `cache` devolve o mesmo que com `cache={}`) diria o que a guarda protege. Vira cartão depois do merge.

## Critério → teste → resultado
O pedido não numera `CA-n` para o P1b; a obrigação é a regra de cobertura por operando: a condição nova de raiz and/or pede um mutante com teste por operando, a troca (pares juntos, texto fora da condição igual) tira do `ast` só ele, com as travas A1b, A6 e A7.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Troca que tira só um operando o cobre; operador, par ausente, par em dois operandos ou em duas condições não cobre | `ParEscudo.*`, `TrocaLarga.*` (`test_cobertura_por_operando.py`) | par ausente ou sobreposto, duas cópias, operador trocado, grupo apagado | passou; 14 caem na base (asserção) |
| Operando novo sem mutante sai 1; só equivalente sai `só equivalente`; isenta libera os operandos | `CondicaoNova.*` | operando sem mutante em condição com mutante; isenta | passou; 6 caem na base (asserção) |
| Teto de 5000 somando os operandos; parse do mutado uma vez por chamada; cache com o `para` na chave | `CondicaoNova.test_soma_de_operandos_acima_do_teto_sai_2`, `CustoECache.*` | 5001 operandos; condição larga | passou; passam na base (guardas de custo, provadas por mutante) |
| Specs e testes antigos ajustados seguem provando o mesmo | `test_forge_mutante.Cobertura` (movida/coberta, isenta velha) | movida, isenta velha | passou |

## Cenários e resultado real

Vermelho antes do verde (`bin/forge-testes --vermelho add31a5ddb7dfb3226aaf69faa7df1d3b3e24759 --modulos test_cobertura_por_operando`, saída 0):
```
vermelho: base=add31a5ddb7d head=fb05c21e10df módulos=test_cobertura_por_operando (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-cobertura-por-operando.md
contagem: não prova (passa na base)=17; prova (asserção)=20
```
Nenhum teste cai no HEAD. Os 17 que passam na base são guardas de comportamento preservado (piso sem and/or, `not` como folha, teto, cache, janela): a base já os cumpria, então o vermelho deles vem da mutação (abaixo), não da base.

Testes antigos ajustados (`test_forge_mutante.py`, 16 linhas): em `test_condicao_movida_coberta...` e `test_isenta_velha...` o mutante único virou um por operando (M1 e M2), porque a regra nova pede um por operando em condição and/or nova. Conferi o diff: as asserções de `movida`, `apagada`, o `coberta` e o rc seguem as mesmas; só a linha `coberta` ganhou o segundo id. O que provavam (movida pareada à apagada, isenta velha sai 1 por ramo) segue provado. As specs `guarda-sem-mutante*.json`, `v049-cobertura-preparo.json` e `v048-mutante-trocas-lista.json` só trocaram o trecho `de`/`para` para o código refatorado (`nos`, `mutado`), sem trocar a guarda nem os testes que devem cair.

Mutação (logs oficiais, sem rerrodar): `-a` 41 mortos, `-b` 8 mortos, rc=0, nenhum sobrevivente. Pedido de controle: um mutante por condição e por operando do diff, `OP1` a `OP41`.

OP4 e OP5 (mortes por erro, `(erro)`), lidos no código e no teste declarado:
- OP4 (`bin/forge-mutante:664`, `if nos is None else nos` vira `if False else nos`): com `nos=None` o mutante itera `None` e levanta `TypeError`. O teste declarado, `Preparo.test_condicoes_usa_a_arvore_recebida`, chama `condicoes(texto, arvore)` e `condicoes(texto)` sem `nos` e afirma a lista devolvida (`[("aaa_flag", 1, 1, 3, 11)]` e `[]`). O erro é o modo natural de falha do mutante (não há saída errada para comparar, há exceção); o teste prova o comportamento (sem `nos`, a função acha os nós pela árvore recebida), não só quebra. O ramo `else nos` com `nos` dado fica fora dele; é o caminho da chamada `condicoes(depois, nos=cabeca.nos)` em `:891`, exercido pelos testes de `CondicaoNova`.
- OP5 (`:720`, `{} if cache is None else` vira `is not None`): sem cache, o mutante deixa `cache=None` e `mutado` levanta `TypeError` ao fazer `pares not in cache`. O teste declarado, `Cobertura.test_troca_que_nao_muda_o_ast_e_mutante_de_fachada`, chama `casa` sem `cache` (o auxiliar `self.casa` não passa) e exige `ValueError` por `assertRaises`; `TypeError` não é `ValueError`, então o teste falha sob o mutante por não receber o `ValueError` esperado. Prova que `casa` sem cache cria o seu e conclui o veredito de fachada; a morte por erro e a por asserção coincidem, porque `assertRaises(ValueError)` é a asserção. Ressalva (A1): o único chamador de produção (`:906`) sempre passa `cache`, então o padrão só vive nos testes, e o teste que o guarda tem outro nome e outro foco.

O que muda: nada bloqueia. As duas mortes valem como prova do comportamento declarado.
