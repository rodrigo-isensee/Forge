---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-tira-tmp-pack
commit: d58c0d88dc86777c9f9dbc4b74f29af9692e11e3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, a limpeza tira a sobra velha do git (PR 1834, E1.4114)

**Aprovado, sem achado.**

- ci: d58c0d88dc86777c9f9dbc4b74f29af9692e11e3 verde

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por ser uma etapa que apaga arquivos.

## Pode sair algo que não é sobra velha do git?
**Não no uso normal. Achei um caso extremo, sem perda de dados.** Um git vivo fecha o arquivo pouco antes de lhe dar o nome final. Se ficar parado nesse ponto por mais de 24 h, a limpeza tira o arquivo.

Reproduzi com um git de verdade, parado nesse ponto, e com a data do arquivo recuada à mão. Com a data real, o arquivo ficou. Com 3 dias, saiu: o comando do git terminou com erro (128) e a conferência do repositório passou. É limite, não achado: pede uma pausa de um dia num intervalo muito curto, e ninguém ganha nada com isso.

## Alguma cópia muda de destino?
**Não, em nada do que sondei.** As mesmas cópias, com e sem a sobra, em pasta descartável:

| Modo | Linhas das cópias e código de saída |
|---|---|
| `--seco` e `--apagar` | iguais |
| `--enviadas`, `--seco` e `--apagar` | iguais |
| `--entregues --apagar` | iguais |

Nas cópias reais, só com `--seco`: a develop e este head deram a mesma lista, 37 sairiam e 85 ficam, e nenhuma sobra foi apontada.

## O que foi sondado
- **Os casos de ataque do desenho:** os 20 testes do módulo novo passaram aqui.
- **Sorteio:** 468 arquivos com nome, idade, número de links, pasta e estado (aberto ou não) variados, comparados com uma regra escrita à parte. Saíram 11, todos esperados; nenhuma divergência.
- **Processo real que nega a leitura:** com o arquivo aberto por ele, o arquivo fica e a rodada avisa.
- **Arquivo aberto só como referência, sem leitura:** fica.
- **Arquivo aberto só por uma linha de execução com tabela de arquivos própria:** sai. O git não trabalha assim; é limite.

## Limites
- **Não sondado:** o arquivo aberto por outra montagem. O sandbox negou criar uma. A comparação por dispositivo e inode (`bin/forge-copia:2070`) cobre o caso na leitura, e o teste do módulo a prova por link e por segundo nome.
- Os limites que o PR declara seguem valendo: processo que o sistema não mostra e o instante entre a conferência e o apagar.
- Falta a medida, já declarada no PR, de quantos processos negam a leitura fora do sandbox. Ela decide o ganho, não a segurança.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum.
- **Ferramentas:** leitura do diff, os testes do módulo e as sondas acima. Suíte e mutação só pelo CI. Nenhuma varredura de segredo ou de dependência: a ferramenta de segredos não está instalada aqui, e o diff não traz dependência nova.
