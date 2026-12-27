---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-parecer
commit: 5090eab749499aba55348d33f9eeb6e49f9d17cc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, parecer já enviado não segura a cópia terminada (PR 1832, E1.4103)

**Aprovado.** O A1 da rodada anterior e o enxerto estão fechados, no `limpar` e no `varrer`, em clone e em worktree. Resta um achado sem caminho de ataque, que pode virar cartão.

- ci: 5090eab749499aba55348d33f9eeb6e49f9d17cc verde

No run desse sha, as dez partes da suíte, a instalação, a catraca e a mutação das três specs estão verdes. Só a `bateria` está pendente, à espera dos pareceres.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por afrouxar a guarda COPIA-LIMPAR-PYCACHE de uma remoção de arquivos.

## Achados
- A1 (recomendado) bin/forge-copia:169 · não explorável: um arquivo interno do git adulterado à mão ainda faz um commit não enviado passar por enviado. A develop já tem o mesmo limite na cópia sem parecer. Correção de uma linha, testada: a conferência deixa de ler esse arquivo

## Sondas

## O PR inteiro solta algo fora da decisão do dono (2026-12-26 12:53)?
**Não, em nenhuma forma de uso normal do git que testei.** A ressalva é o dado interno do git forjado à mão:

- São dois casos: o do A1 e o registro local de "já enviado" apontado à mão para um commit que nunca saiu.
- Neles, com parecer igual a um arquivo do commit, a develop segura e este head solta. Quem segurava era o parecer, não a conferência do commit.
- Sem parecer na cópia, a develop já solta os dois. O limite é anterior a este PR.

**Clone raso com tudo enviado e parecer publicado: está dentro da decisão.** Só restam nele registros do Forge e parecer idêntico ao enviado. O mesmo clone raso com um commit não enviado segue ficando.

## Delta lido
De `abcec2f2` a `5090eab7`, em `bin/forge-copia`: a função `historico_trocado()` e a mensagem dela na `sujeira()`. Li também os testes e os mutantes do delta, e o diff inteiro de `bin/` contra a develop.

- O outro espaço de trocas no ambiente segura a cópia com qualquer valor, mesmo vazio.
- O enxerto é procurado no caminho que o próprio git informa, e por isso o arquivo indicado pelo ambiente entra na mesma conferência. Link, mesmo sem alvo, e erro de leitura seguram.

## O ataque refeito
Repositórios temporários, com três programas. Cada caso rodou em clone e em worktree, no `limpar` e no `varrer --apagar`, e olhei se a pasta seguia no disco. "Em parte" quer dizer que saiu só no `limpar`.

| Caso | develop | head anterior | este head |
|---|---|---|---|
| Controle: cópia limpa | sai | sai | sai |
| Controle: parecer publicado | fica | sai | sai (a mudança do PR) |
| Controle: parecer diferente | fica | fica | fica |
| Controle: commit não enviado, com parecer | fica | fica | fica |
| Outro espaço de trocas no ambiente, com valor ou vazio | fica | sai | fica |
| Enxerto com parecer: no arquivo padrão, por link ou pelo ambiente (caminho absoluto, relativo ou com quebra de linha) | fica | sai em parte | fica |
| Enxerto sem parecer: no arquivo padrão ou pelo ambiente (caminho com quebra de linha) | sai em parte | sai em parte | fica |
| Clone raso, tudo enviado, parecer publicado | fica | sai | sai |
| Clone raso, tudo enviado, sem parecer | sai | sai | sai |
| Clone raso, commit não enviado, com parecer | fica | fica | fica |
| Arquivo interno adulterado, com parecer | fica | sai | **sai (A1)** |
| Arquivo interno adulterado, sem parecer | sai | sai | **sai (A1)** |
| Registro local de "já enviado" forjado, com parecer | fica | sai | sai |
| Registro local de "já enviado" forjado, sem parecer | sai | sai | sai |

## Detalhe do A1
- **Caminho:** não há. O git não grava esse estado sozinho, e quem consegue escrever dentro do `.git` da cópia já pode apagá-la diretamente.
- **Severidade:** informativa.
- **Correção mínima:** desligar a leitura desse arquivo nas opções fixas da conferência. Numa cópia descartável, os casos do A1 passaram a ficar e os quatro controles não mudaram. Esforço P, dono: o autor do PR.
- **O registro forjado** não tem correção local: só a consulta ao origin o desmente. Fica como limite conhecido, anterior ao PR.

## Achados anteriores
- A1 da rodada anterior (outro espaço de trocas no ambiente): corrigido e provado nas duas vias.

## Riscos aceitos e ferramentas
- **Cópias reais, só com `--seco`:** 111 entradas; 4 sairiam com a develop e 31 com este head, e nenhuma ficou por histórico trocado. Nada foi apagado.
- **Condição de instalação, não deste merge:** guardar a saída do `varrer --seco` da versão nova e conferir uma amostra no origin.
- **Não sondado:** os modos `--enviadas` e `--entregues`. O segundo se recusa dentro do sandbox, e não contornei a recusa.
- **Ferramentas:** leitura do diff, os 6 testes de `HistoricoTrocado` (verdes) e as sondas acima. Mutação só pelo CI. Nenhuma varredura de dependência ou segredo: o diff não traz nenhum dos dois.
