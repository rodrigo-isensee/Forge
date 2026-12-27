---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-rele-status
commit: c88b351c464fb3451eaf14c8ec389027dccb3992
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, a cópia é relida depois da última consulta (PR 1833, E1.4106)

**Reprovado, por um bloqueante de correção pequena.** Os dois casos que o PR quer fechar estão fechados, no `limpar` e no `varrer`, em clone e em worktree. Mas o PR também solta uma cópia que a develop segura, com o índice de commits danificado, e declara que isso não acontece.

- ci: c88b351c464fb3451eaf14c8ec389027dccb3992 verde

Só a `bateria` está pendente, à espera dos pareceres.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por mudar a guarda de uma remoção de arquivos.

## Achados
- A1 (bloqueante) bin/forge-copia:1189 · defeito provado: a 1.ª leitura dos commits acusa sem o índice e não o lê; o erro dele se perde, e a releitura, que percorre menos commits, pode não o achar. Com PR mesclado, sai cópia que a develop segura. Correção: ler sempre das duas formas; o erro de qualquer uma segura

## Sondas
- S1 · worktree, PR mesclado com o mesmo head, índice com pai inválido 5 commits abaixo do HEAD, `limpar` · espera: fica, como na develop · obtido: a cópia foi apagada, rc 0
- S2 · a mesma worktree e o mesmo dano, `varrer --apagar` · espera: fica, como na develop · obtido: a cópia foi apagada, rc 0
- S3 · clone, PR mesclado com o mesmo head, índice com pai inválido 16 commits abaixo do HEAD, `limpar` · espera: fica, como na develop · obtido: a cópia foi apagada, rc 0

## Os dois casos fecharam?
Sim. Repositórios temporários; olhei se a pasta seguia no disco.

| Caso | develop | este head |
|---|---|---|
| Arquivo novo durante a última consulta (clone) | sai | fica |
| Parecer trocado durante a última consulta (clone) | sai | fica |
| Índice de commits que esconde um commit não enviado, com e sem parecer (clone e worktree) | sai | fica |
| Controles: cópia limpa e parecer publicado | sai | sai |
| Controles: parecer diferente e commit não enviado | fica | fica |

Na worktree, a escrita durante a consulta está coberta pelos testes do PR, que rodei: 13 verdes.

## Detalhe do A1
Cada linha vale para o `limpar` e o `varrer --apagar`. O dano é um pai inválido no commit indicado; o item tem 13 commits.

| Commit com o dano | Tipo | develop | este head | com a correção |
|---|---|---|---|---|
| HEAD | clone e worktree | fica | fica | fica |
| HEAD~3 | worktree | fica | fica | fica |
| HEAD~5 e HEAD~9 | worktree | fica | **sai** | fica |
| HEAD~13 | clone e worktree | fica | fica | fica |
| HEAD~16 | clone e worktree | fica | **sai** | fica |
| HEAD~3, HEAD~5 e HEAD~9 | clone | sai | sai | sai |
| HEAD~20 | clone e worktree | sai | sai | sai |

- **Condição:** o head do PR já está na cópia, o caso comum. Se falta, a busca falha no mesmo dano e a cópia fica.
- **Efeito:** nos casos provados nada se perde, porque os objetos mostram que tudo foi enviado. O que se perde é a guarda, que o PR diz manter.
- **Caminho de ataque:** não há; o dano vem de falha de disco ou de gravação. Severidade baixa.
- **Por que bloqueia:** é defeito provado e contraria a declaração de que a mudança só segura mais. O PR não tem o rótulo que um afrouxamento pede.
- **Correção mínima, testada em cópia descartável:** em `ler_nos_dois`, voltar cedo só no erro; sem erro, ler também com o índice, devolver o rc dessa leitura e a saída de quem acusou. Os 13 testes do PR seguem verdes.
- **Teste que falta:** o erro do índice só na primeira leitura dos commits. O teste atual simula o erro em todas, e por isso não vê o caso. Pede também um mutante.
- **Esforço:** P. **Dono:** o autor do PR.

## O resto que a develop segura
- **`--enviadas`:** o mesmo dano em cinco profundidades, em clone e em worktree, deu o mesmo resultado na develop e aqui.
- **Outros danos:** árvore e data trocadas no índice, em HEAD~9, também não mudam o resultado.
- **Cópias reais, só com `--seco`:** develop, este head e a versão corrigida deram a mesma lista: 34 sairiam e 81 ficam. Nada foi apagado.

## O instante que resta
- **O que cabe:** a escrita feita depois da última leitura do status e antes do apagar ainda se perde, nos dois modos e nos dois tipos de cópia. Provei escrevendo na última varredura da pasta.
- **Tamanho:** de 17 a 55 ms em cópia pequena, só com leitura local; cresce com o número de arquivos.
- **Explorável?** Não. Quem escreve na cópia já pode apagá-la, e não ganha nada com a corrida. O risco é de perda acidental.
- O limite é anterior ao PR, que o encurta e o declara. Não é achado.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum.
- **Não sondado:** o `--entregues`, que se recusa dentro do sandbox; não contornei a recusa.
- **Ferramentas:** leitura do diff, os 13 testes novos e as sondas acima. Suíte e mutação só pelo CI. Nenhuma varredura de dependência ou segredo: o diff não traz nenhum dos dois.
