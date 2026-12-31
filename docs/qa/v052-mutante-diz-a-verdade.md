---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-diz-a-verdade
commit: 9dcd55cc68f4a3d9b69c2a6c3125de6f9c0542a7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052 (mutante diz a verdade, PR 1989, E900.1040), revalidação

Delta testado: `a48734ea3670..9dcd55cc68f4`. No código, muda a ordem: a conferência em cópia limpa do `--base` roda depois do veredito de todos os mutantes de todas as specs da chamada, e só se todos saíram com 0. Sem defeito novo.

afrouxamento real: não. Contra a develop (`2f3d3289`), nenhum caso válido das sondas sai com código menor no head, com `--base` ou na spec inteira: a conferência só troca 0 por recusa. Contra o head antes aprovado há duas diferenças para menor, nenhuma abaixo da develop: sobrevivente junto com aceito recusável sai 1 (antes 2; develop 1), e o primeiro item de Limites.

- ci: 9dcd55cc68f4a3d9b69c2a6c3125de6f9c0542a7 verde

Pendente só `catraca (espera rótulo)`. Suíte e mutação são as do CI: os `mutação (specs do diff)` passaram, inclusive os das três specs `v052-mutante-diz-a-verdade`. A mutação não foi rodada localmente, por carga.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| estado deixado fora da cópia pela conferência não muda veredito da rodada | CT-22 | uma spec e dois pedidos, nas duas ordens, `--processos 4` | passou |
| sobrevivente ou inválido junto com aceito recusável segue falhando | CT-23 | código e texto, duas ordens | passou |
| nenhum aceite com `--base` que a develop recusava | CT-24 | código de saída, develop x head | passou |
| casos legítimos seguem saindo 0 | CT-25 | equivalente, várias trocas, uma troca, sem cortado, pedido sem cortado | passou |
| sinal durante a conferência e `--log` | CT-26 | saída diferente de 0, sem sobra temporária | passou |
| um mutante por linha de guarda mudada | CT-27 | um por operando do `and` | passou |

CT-15 a CT-19 foram reexecutados dentro de CT-24. CT-20 (tempo) não foi medido de novo.

## Cenários e resultado real
Repositórios descartáveis, specs de brinquedo; ferramenta da develop, do head aprovado (`a48734ea3`) e do head.

- CT-22: um teste da conferência do primeiro mutante deixa arquivo fora da cópia, e o segundo dependia dele. Head `--base` sai 2 nas 10 variações (segundo mutante cortado ou não), como a develop; o head anterior saía 0 quando o primeiro mutante vinha antes. O arquivo não chega a ser criado na rodada recusada.
- CT-23: aceito recusável sozinho: head 2, com a linha do veredito (`falta a conferência em cópia limpa`) e depois `inválido ... em cópia limpa`. Com sobrevivente (uma spec e dois pedidos, duas ordens; várias trocas e equivalente): head 1, como a develop; o texto traz `sobreviveu` e, no outro, `falta a conferência em cópia limpa`, sem conferir. Com inválido: 2.
- CT-24: os 63 casos da rodada anterior (49 pelo roteiro geral e 14, os de contador fora da cópia, pelo que zera o contador): nenhum com código menor no head que na develop, com `--base` ou na spec inteira.
- CT-25: saem 0 nos três, em uma spec, dois pedidos nas duas ordens e `--processos 4`; no head, cada aceito cortado tem a linha `conferido em cópia limpa`; sem cortado não há segunda rodada. Várias trocas sem efeito seguem saindo 1.
- CT-26: SIGTERM na conferência sai 143, com o motivo e `nada foi provado`, sem pasta temporária. Com `--log`, a recusa sai 2 e o aceite 0.
- CT-27: `--conferir --base 2f3d3289` sai 0. `--cobertura --base 2f3d3289`: nenhuma linha `sem mutante` nem `apagada`. Contra `a48734ea3`, a linha `apagada` é a da recusa que saiu do `provar`; as linhas novas têm mutante.

## Vermelho antes do verde
`bin/forge-testes --vermelho a48734ea36701bcdc6b3b23b6a9fb745cf06aa34 --modulos test_mutante_diz_a_verdade`, 34 testes, nenhum caiu no head:

```
vermelho: base=a48734ea3670 head=9dcd55cc68f4 módulos=test_mutante_diz_a_verdade (restrito por --modulos)
CorteDosTestes.test_a_conferencia_e_so_dos_cortados · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_a_conferencia_so_roda_depois_das_rodadas_de_todos_os_pedidos · H=ok · B=falha · prova (asserção)
CorteDosTestes.test_a_conferencia_so_roda_depois_do_veredito_de_todos_os_mutantes · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=31; prova (asserção)=3
```

O quarto teste novo (a conferência que passa não apaga o sobrevivente) passa na base: guarda a linha nova e é cobrado pela spec `-3`, verde no CI. Rodada local como root; o CI roda sem.

## Limites
- Com `--base`, um teste cujo resultado depende de estado deixado fora da cópia por outra execução pode mudar o resultado da conferência, conforme a ordem dos mutantes; nesses casos o código é o da develop, que não confere. A spec inteira pode diferir, como já ocorre na develop.
- Quando a rodada já falhou, o aceito cortado fica sem conferir e a linha dele diz isso; a conferência vem na chamada em que todos saírem com 0.
- Sinal durante a limpeza final, ou um segundo sinal em seguida, pode deixar a pasta temporária: anterior a esta entrega, sem mudança no delta.
