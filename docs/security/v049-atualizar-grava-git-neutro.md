---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro
commit: 69054f293947e8c1cd986c7ffcb0b9f4acd9ce26
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049-atualizar-grava-git-neutro (PR 1738, E1.3867)

A proteção que o PR promete funciona. O veredito é reprovado por um defeito de comportamento provado: com submódulo em outro commit, a volta atrás, que concluía antes do PR, passa a recusar.

afrouxamento real: não. Nenhuma guarda, teste ou limiar sai. Os cinco mutantes alterados só acompanham o texto novo das linhas, com a mesma guarda.

## Gatilhos
Gatilhos: execução de comando do git em pasta de projeto, no fluxo de atualização.

## Achados
- A1 (bloqueante) bin/forge-upgrade:51 · reproduzido (S1): com submódulo em commit diferente do da develop, ele fica pendente na branch do upgrade e o forge voltar-versao (:116) recusa por mudanças não salvas, mandando salvar ou desfazer no projeto. Na base f0b87856 a mesma volta conclui.
- A2 (recomendado) bin/forge-atualizar:508 · lido: quando o forge-upgrade conclui, a saída dele só serve para achar a linha do gh pr create (:519); o aviso do submódulo em outro commit não chega a quem usa o forge atualizar, que ainda lê "Para voltar: forge voltar-versao" (:537).
- A3 (recomendado) bin/forge-upgrade:45 · não explorável: a leitura em modo texto troca o retorno de carro do nome por quebra de linha; submódulo com esse caractere no nome não casa com a exclusão e entra no commit da migração (reproduzido), como antes do PR. Ler em bytes, como faz o forge_versoes.

## Sondas
- S1 · upgrade com a branch atual apontando outro commit de `sub`; depois `forge-voltar-versao --ja-confirmado` · espera: rc=0 e volta à branch de antes, como na base · obtido: rc=1, "Há mudanças não salvas neste projeto", segue na branch do upgrade

## Detalhe dos achados
**As gravações deixam de executar o que o projeto define?** Nos submódulos registrados, sim, nos passos que o PR altera: criar a branch, gravar a migração, buscar a develop (nos dois comandos) e listar conflitos. Cada teste confere primeiro que a isca roda com o git comum e depois que o código do Forge não a roda. Os filtros e ganchos do próprio projeto, no repositório de cima, continuam valendo na gravação: o PR não promete mudar isso, e o conteúdo gravado depende deles.

**A volta atrás funciona se parar no meio?**
- Conflito com a develop: sim, a mesclagem é desfeita, com teste.
- Restauração depois da troca do plugin: sim, e agora só pelo nome exato do arquivo.
- `forge voltar-versao` com o submódulo no mesmo commit: sim, conclui.
- `forge voltar-versao` com o submódulo em outro commit: não (A1). Depois de um `git submodule update`, conclui.
- Migração que para no meio com o submódulo em outro commit: a volta recusa, mas já recusava na base; não é regressão deste PR.

**A1.** Severidade média: a pessoa perde a volta oferecida pelo próprio comando, e a orientação que recebe é a que este PR tirou do `forge atualizar` por não resolver submódulo (`bin/forge-atualizar:62`). Nada se perde sozinho. Correção mínima: a volta reconhecer a pendência que é só commit de submódulo registrado e seguir, ou recusar dizendo a pasta e o `git submodule update`; com teste do upgrade seguido da volta nesse estado. Esforço P. Dono: tech-lead.

**A2.** Severidade baixa. Correção mínima: o `forge atualizar` repassar a linha do aviso quando ela existir, com teste. Esforço P. Dono: tech-lead.

**A3.** Severidade informativa. Esforço P. Dono: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: leitura do diff inteiro; os dois módulos de teste do diff, 40 testes verdes aqui; sondas em repositório de brinquedo no head e na base. Suíte e mutação das specs do diff: CI do PR 1738 verde no head revisado. O caso do filtro de arquivos grandes foi visto só com o filtro de brinquedo do teste: a ferramenta real não está instalada aqui.
