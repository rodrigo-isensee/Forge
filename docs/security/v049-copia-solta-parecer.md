---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-parecer
commit: abcec2f22aaccb2550cd903562a942e8f48e0619
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, parecer já enviado não segura a cópia terminada (PR 1832, E1.4099)

**Aprovado, com um achado recomendado, a corrigir antes do merge e do rótulo.** A correção segura o caso que o review reproduziu. Resta uma variante rara dele, que depende do ambiente de quem roda a limpeza.

- ci: abcec2f22aaccb2550cd903562a942e8f48e0619 verde

No run desse sha, as dez partes da suíte, a instalação, a catraca e a mutação das três specs estão verdes. Só a `bateria` está pendente, à espera dos pareceres.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por afrouxar a guarda COPIA-LIMPAR-PYCACHE de uma remoção de arquivos.

## Achados
- A1 (recomendado) bin/forge-copia:1269 · a conferência das trocas só olha o espaço de nomes padrão; com outro definido no ambiente, a cópia que a develop segurava sai (reproduzido). Segurar a cópia quando o ambiente define outro espaço, com teste

## Sondas

## O PR inteiro solta algo fora da decisão do dono (2026-12-26 12:53)?
**Sim, um caso: o do A1.** Não achei outro, nas sondas nem na leitura do diff inteiro contra a develop. O rótulo `afrouxa-regra` deve esperar a correção, porque a decisão não cobre esse caso.

## Delta lido
De `5ca0eb4a` a `abcec2f2`, em `bin/forge-copia`: a função `historico_trocado()` e a chamada dela na `sujeira()`. A função lista as trocas pelo git e lê a pasta à parte. Falha do git e pasta que não abre seguram a cópia. A chamada vale no `limpar` e no `varrer`, e se repete na segunda conferência, antes de apagar.

## O ataque refeito
Repositórios temporários, com três programas: a develop, o head anterior e este head. Cada caso rodou em clone e em worktree, no `limpar` e no `varrer --apagar`, e olhei se a pasta seguia no disco.

| Caso | develop | head anterior | este head |
|---|---|---|---|
| Controle: cópia limpa | sai | sai | sai |
| Troca da árvore, ref solta | fica | sai | fica |
| Troca da árvore, ref empacotada | fica | sai | fica |
| Ref quebrada, clone | fica | fica | fica |
| Ref quebrada, worktree | fica | sai | fica |
| Trocas desligadas na config global | fica | sai | fica |
| Pasta das trocas como link | fica | sai | fica |
| Outro espaço definido no ambiente, ref solta ou empacotada | fica | sai | **sai (A1)** |
| Outro espaço definido no ambiente, ref quebrada, clone | fica | fica | fica |
| Outro espaço definido no ambiente, ref quebrada, worktree | fica | sai | **sai (A1)** |
| Outro espaço no ambiente, troca no espaço padrão | sai | sai | fica |
| Ref comum para objeto só local, sem ambiente mudado | sai | sai | sai |

## Detalhe do A1
- **Caminho:** não há atacante. Quem usa a troca com outro espaço de nomes e roda a limpeza no mesmo ambiente perde, no clone, um objeto que só existia no git local. Na worktree, por leitura, o objeto fica no repositório principal.
- **Severidade:** baixa. Os arquivos da cópia são iguais aos do commit enviado, e a develop já solta o mesmo objeto quando o ambiente não está mudado (última linha da tabela).
- **Por que não bloqueia:** é a mesma natureza do achado do review, que foi recomendado; o critério não mudou.
- **Correção mínima:** a `historico_trocado()` também segura quando o ambiente define outro espaço. Testei essa condição numa cópia descartável: os casos do A1 passaram a ficar, e o controle seguiu saindo. Esforço P, dono: o autor do PR.

## Achados anteriores
- Segurança, no head `5ca0eb4a`: nenhum. A linha daquele parecer que dizia que a troca da árvore ficava não valia para o caso que o review reproduziu.
- Review A1: corrigido no espaço padrão; o resto é o A1 deste parecer.

## Riscos aceitos e ferramentas
- **Cópias reais, só com `--seco`:** 108 entradas; 4 sairiam com a develop e 31 com este head, e nenhuma ficou por histórico trocado. Nada foi apagado.
- **Condição de instalação, não deste merge:** guardar a saída do `varrer --seco` da versão nova e conferir uma amostra no origin.
- **Não sondado:** os modos `--enviadas` e `--entregues`. O segundo se recusa dentro do sandbox, e não contornei a recusa.
- **Ferramentas:** leitura do diff, os 4 testes novos de `HistoricoTrocado` (verdes) e as sondas acima. Mutação só pelo CI. Nenhuma varredura de dependência ou segredo: o diff não traz nenhum dos dois.
