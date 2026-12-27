---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-parecer
commit: 5ca0eb4afe7f95423455db76c2725984c5c63835
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, parecer já enviado não segura a cópia terminada (PR 1832, E1.4093)

**Aprovado, sem achado bloqueante.** O rascunho só deixa de segurar a cópia quando os bytes dele estão num arquivo comum do commit que a conferência exige na origem. Nas sondas, tudo o que difere disso ficou no disco.

- ci: 5ca0eb4afe7f95423455db76c2725984c5c63835 verde

No run desse sha, as dez partes da suíte, a instalação, a catraca e a mutação das duas specs estão verdes. Só a `bateria` está pendente, à espera dos pareceres.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por afrouxar a guarda COPIA-LIMPAR-PYCACHE de uma remoção de arquivos.

## Achados

## Sondas

## O que foi sondado
Repositórios temporários, sem o privilégio que ignora a permissão. Cada linha rodou no `limpar` e no `varrer --apagar`, em cópias separadas, olhando se a pasta seguia no disco.

| Caso | Resultado |
|---|---|
| Controle: rascunho igual ao enviado, em clone e em worktree | sai (na develop, o clone fica) |
| Link em cada um dos quatro níveis do caminho, com o alvo igual ao enviado | fica, alvo intacto |
| 1 MiB exato e 1 MiB mais 1 byte, ambos no commit enviado | sai o primeiro, fica o segundo |
| FIFO no lugar do rascunho | não pendura; a cópia sai, sem conteúdo a perder |
| Rascunho igual só a um commit não enviado | fica, pelo commit fora da origem |
| Onze nomes hostis (quebra de linha, retorno de carro, byte inválido, espaço, maiúscula, subpasta, começo com `-` ou `.`) e repositório aninhado | fica |
| Fim de linha trocado, com conversão no `.gitattributes`, no `info/attributes` e na config da cópia | fica |
| Pasta com nome de parecer e arquivo dentro | fica |
| `git replace` da árvore, do commit e do blob | fica |
| No índice, `add -N`, tipo fora da lista, vazio, um byte a mais | fica |
| Rascunho ou pasta sem leitura, HEAD sem ramo, árvore ausente | fica |

## Alcance da decisão do dono (2026-12-26 12:53)
**O código não solta conteúdo além do decidido.** A comparação vale para qualquer arquivo comum do HEAD, não só para os das pastas de parecer: um rascunho igual a outro arquivo enviado, ou vazio com um vazio no HEAD, também sai. Nenhum byte se perde, porque o conteúdo está no commit enviado. Mudança, commit não enviado, stash e parecer diferente seguem segurando.

## Troca do parecer no meio do caminho
A prova mora na `sujeira()` (`bin/forge-copia:1309`) e é refeita a cada chamada dela. Troquei o rascunho em três momentos, e os bytes novos ficaram no disco em todos:
- no `limpar`, antes da segunda conferência (`bin/forge-copia:1443`);
- no `varrer --apagar`, antes da segunda conferência;
- no `varrer --apagar`, logo depois da troca de nome: a releitura viu a diferença e a cópia voltou ao nome.

## Leitura do código
- **Caminho:** casado inteiro, só com caracteres simples no nome do pedido e quatro tipos fechados (`bin/forge-copia:1239`).
- **Leitura:** pelos descritores, sem seguir link nem esperar, com teto; o sha sai dos bytes do disco, sem filtro da cópia.
- **Erro:** leitura que falha ou `ls-tree` com código diferente de zero dá falso, e a cópia fica.
- **`--no-replace-objects`:** entra em todo git da conferência (`bin/forge-copia:167`).

## Riscos aceitos e ferramentas
- **Condição de instalação, não deste merge:** guardar a saída do `varrer --seco` da versão nova e conferir uma amostra no origin.
- **Não sondado:** os modos `--enviadas` e `--entregues`; por leitura, passam pela mesma `sujeira()`. O `--entregues` se recusa dentro do sandbox, e não contornei a recusa.
- **Ferramentas:** leitura do diff, os 14 testes novos do PR (verdes) e as sondas acima. Mutação só pelo CI. Nenhuma cópia real foi tocada. Nenhuma varredura de dependência ou segredo: o diff não traz nenhum dos dois.
