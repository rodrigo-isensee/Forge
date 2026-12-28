---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-em-uso-fica
commit: 7399bb63b548dcdda9c7bf57880ce5795bcc3b1c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, a limpeza não apaga a cópia em uso (PR 1836, E1.4166)

**Aprovado, com duas recomendações.** A limpeza segura a cópia em uso nas formas comuns. Sobram duas corridas estreitas, reproduzidas com o momento forçado, e quatro formas de uso que a conferência não vê.

- ci: 7399bb63b548dcdda9c7bf57880ce5795bcc3b1c verde

afrouxamento real: não. Todo modo que apaga passa a conferir o uso, e a leitura negada, que antes contava como livre, agora segura. Nenhuma recusa saiu: a conferência do `--entregues` mudou de função e continua antes da troca de nome (`bin/forge-copia:2046`). O ajuste do `/proc` vale só nos testes, e a negação tem teste próprio.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por ser uma etapa que apaga cópias.

## Achados
- A1 (recomendado) bin/forge-copia:2064 · No .lixo/, a sujeira é conferida antes do uso. O programa que entrou antes da troca de nome, grava depois da sujeira e termina antes do uso perde o arquivo gravado: a cópia sai. Reproduzido. Correção: conferir o uso primeiro e a sujeira depois.
- A2 (recomendado) bin/forge-copia:1683 · A lista de processos é lida uma vez. Se o pai listado termina antes da vez dele e deixa um filho nascido depois da lista, o filho vivo na cópia não é visto. Reproduzido. Correção: reler a lista até não haver processo novo.

## Sondas

## Detalhe dos achados
Os dois são de severidade baixa, esforço P, dono `tech-lead`. Não há atacante: o dano é acidental. Só chega a este ponto a cópia limpa e com tudo na origem, então a perda se limita ao que o programa gravar nesse intervalo.

- **A1.** A sonda pôs o programa na pasta logo depois da troca de nome, o mesmo estado de quem entrou pouco antes dela. Não é regressão: a janela entre a sujeira e o apagar já existia, e o PR fecha o caso do programa que continua vivo. Sobra o que termina nesse meio. Com a ordem trocada numa cópia descartável do programa, a mesma sonda segurou a cópia e o arquivo. O caso do programa que continua vivo também seguiu seguro.
- **A2.** Para a cópia sair, a segunda conferência tem de falhar assim, e a primeira também não pode ter visto o programa. O caso real é o comando que passa o trabalho para segundo plano e termina. Uma nova leitura, logo depois, viu o filho.

## O que foi sondado

| Uso da cópia | Resultado |
|---|---|
| pasta de trabalho numa subpasta, direta ou por link | fica |
| arquivo aberto por link; pasta aberta só como referência | fica |
| programa que entra depois da primeira conferência e continua vivo | fica, volta ao nome |
| arquivo só mapeado na memória, já fechado (o PR declara) | sai |
| executável da cópia, com a pasta de trabalho fora dela | sai |
| roteiro da cópia já lido e fechado, com a pasta de trabalho fora dela | sai |
| pasta de trabalho só de uma linha de execução | sai |

Nas quatro últimas linhas, "sai" quer dizer que a conferência de uso dá a cópia por livre; as outras travas continuam valendo. São limites, não achados: a definição de uso do PR é pasta de trabalho, raiz ou arquivo aberto, e a versão anterior também não via esses casos.

Sobra no `.lixo/` que é link ou arquivo solto: não sai, e o alvo do link ficou intacto.

## Limites
- **Leitura negada por processo de verdade:** no sandbox, o processo 1 nega a leitura e a cópia fica, como o PR avisa. Fora do sandbox não medi.
- **Não sondado:** cópia vista por outra montagem e a limpeza numa pasta de cópias real.
- **Tempo:** a conferência levou de 0,2 s a 0,4 s numa cópia do Forge, com a máquina carregada.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum.
- **Ferramentas:** leitura do diff, os dois módulos de teste pedidos no brief e as sondas acima, em pasta descartável. Suíte e mutação só pelo CI. Não houve varredura de segredo nem de dependência; o diff não traz dependência nova.
