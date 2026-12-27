---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-tmp-pack-base
commit: ae1269f638052dc413f3d045719ab077ac95f759
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, a limpeza alcança a base de objetos (PR 1835, E1.4120)

**Aprovado, sem achado.**

- ci: ae1269f638052dc413f3d045719ab077ac95f759 verde

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por ser uma etapa que apaga arquivos de uma pasta compartilhada.

## Pode sair da base algo que não é sobra velha do git?
**Não, em nada do que sondei.** Num sorteio de 448 arquivos (nome, idade, número de links, aberto ou não, e lugar: a base, as subpastas dela, uma base em criação e a de outro projeto), saíram 9, todos esperados. Nenhum pack, índice ou outro arquivo bom mudou.

Fica o limite já escrito no parecer do PR 1834: um git parado por mais de 24 h entre fechar o arquivo e lhe dar o nome final. Na base ele é mais estreito, porque a atualização normal segura a trava até o fim. Não repeti essa sonda aqui.

## Alguma cópia perde objeto ou muda de destino?
**Não.**
- **Objetos:** três cópias sem nenhum pack próprio, que dependem da base criada pelo próprio programa. Depois da limpeza, a lista de objetos, o histórico e a conferência de cada uma são os mesmos, e os da base também. Contraprova: sem a base, a mesma leitura falha (128).
- **Destino, em pasta descartável:** este head com e sem a sobra e a develop com a sobra deram as mesmas linhas, o mesmo código de saída e as mesmas cópias no fim, em `--seco`, `--apagar`, `--enviadas` (os dois) e `--entregues --apagar`. As consultas ao remoto foram simuladas.
- **Nas cópias reais, só com `--seco`:** as 126 cópias vistas pelas duas versões tiveram o mesmo destino, e 43 sairiam nas duas. A segunda rodada viu mais 3, que nasceram durante a primeira. Nenhuma sobra foi apontada.

## Só a base do origin do principal é tocada?
**Sim.** Com quatro bases lado a lado e 15 formas de origin, só saiu sobra da base daquele origin. Origin com usuário, por outro protocolo, com outra escrita do servidor, vazio ou de caminho local não toca base nenhuma (`bin/forge-copia:2129`).

## Ataques refeitos sobre a base
| Ataque | Resultado |
|---|---|
| Link no lugar de cada um dos quatro níveis, trocado já com a trava na mão | o arquivo de fora fica |
| Pasta de packs trocada depois de aberta | o arquivo de fora fica |
| Arquivo trocado durante a conferência | o novo fica |
| Trava ocupada por outro processo, exclusiva ou compartilhada | a sobra fica, avisa e não espera |
| Trava como link ou como pasta | a sobra fica e avisa; o alvo do link não muda |
| Trava ausente | a sobra fica, e nada é criado |
| Atualizar e desligar a base no meio da limpeza | os dois recusam (2); a base fica inteira e a atualização seguinte passa |
| Git vivo na base, sem a trava | o arquivo fica; morto o git, sai |

Os 30 testes do módulo passaram aqui.

## Limites
- A limpeza não confere o origin gravado dentro da base, que a atualização confere. Com ele trocado, a sobra velha saiu e a base continuou inteira: não há ganho para quem ataca.
- O apagar numa base real não foi provado, só em pasta descartável. O PR já declara isso.
- Seguem os limites declarados no PR: a base é limpa mesmo com `FORGE_BASE=0`, e uma atualização que chegue no instante da limpeza recusa.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum.
- **Ferramentas:** leitura do diff, os testes do módulo e as sondas acima. Suíte e mutação só pelo CI. Nenhuma varredura de segredo ou de dependência: a ferramenta de segredos não está instalada aqui, e o diff não traz dependência nova.
