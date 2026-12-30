---
tipo: revisao-devops
contrato: 1
pedido: v052
branch: melhoria/v052-ci-sem-teste-repetido
commit: f727c2269cea54839f508c284f82a42514be58e1
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-30
---
# Review de devops: v052, envio só de parecer sem repetir a suíte (PR 2015, E900.1207)

## Detalhes

**Aprovado.** Revalidação da volta 1 (`492ff411752b3061b42b15e591baacd6240a0b1e..f727c2269cea54839f508c284f82a42514be58e1`, no domínio: `ci.yml` e `scripts/ci-reaproveita.py`). O passo segue falhando fechado, a espera segue limitada, nada passa a custar dinheiro. O achado recomendado da primeira rodada (esperar rodada já reprovada) está resolvido: o laço sai ao ver parte ou teto sem sucesso, com teste próprio.

- ci: f727c2269cea54839f508c284f82a42514be58e1 verde

Lido em `gh pr checks 2015`: tudo concluído e verde (as 10 partes, o teto de pulados e as specs de mutação do diff), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes; os jobs só de push na develop saem pulados.

afrouxamento real: sim. Em relação à develop: (1) rodada ainda aberta, com as 10 partes e o teto verdes, passa a valer; (2) a prova pode vir de um head até 10 commits atrás, e rodada mais nova ainda sem resultado não a invalida; (3) da volta 1: heads com arquivos diferentes, por exemplo com a develop trazida para a branch, passam a reaproveitar quando o merge de teste só difere em parecer. No restante a volta 1 aperta: compara o conteúdo que a suíte testa, reprovação mais nova derruba o verde antigo, resposta de erro ou cortada reprova.

### O que mudou na operação
- **merge-tree:** dois merges e um diff por head, até 10 heads, com os objetos já baixados (`fetch-depth: 0`). Um merge deste PR mediu milissegundos; não pesa no job. Grava objetos só na cópia descartável do runner. Precisa de git 2.38 ou mais novo (aqui 2.53; no CI o passo roda no `ubuntu-26.04`); erro ou conflito deixa `provada=false`.
- **Sem `--write-tree`:** com dois argumentos o modo é o mesmo. A opção saiu para não esbarrar no teste que proíbe a palavra da permissão de escrita no `ci.yml`; a guarda não mudou e as permissões do token também não.
- **Leituras a mais:** só depois de achado o verde, uma consulta por head mais novo e uma por rodada dele. Sonda local com quatro pareceres depois do código: 12 consultas no total. O número cresce com os commits da branch fora da base (um merge lateral conta); consulta recusada, inclusive por limite de uso, roda a suíte.
- **Prazo:** continua 20 min de espera ao todo e 25 min no job. As leituras depois do verde ficam fora do prazo de 1200 s e cabem na folga de 5 min; job que vence o limite reprova o agregador.
- **Rodada cancelada:** parte ou teto cancelado em head mais novo faz a suíte rodar. Parte pulada não conta, e o teto do PR também sai pulado nesse caso (`needs: [partes-doze, arvore]`).

### Conta do ganho com o prazo de 20 minutos
- Na rodada deste head (run 52804844974): 9 min 45 s da criação ao fim do teto; as 10 partes somam 63 min de máquina. O prazo de 20 min é cerca do dobro do tempo normal.
- Envio de parecer logo depois do código: 1 máquina parada por até uns 10 min, contra 63 min repetidos.
- Código que não fica verde no prazo: até 20 min de máquina e 20 min de atraso a mais, antes da suíte.
- Simulação do corpo do PR (não refeita aqui; só as somas foram conferidas): 60 das 73 repetições somem, 3.719 de 8.426 min (44%); os 8 casos que valiam sobre develop diferente voltam a rodar (cerca de 500 min), e sobram perto de 3.200 min (38%). Esse líquido não desconta a espera: 48 min nas 7 que aproveitam e até 100 min nas 5 que vencem o prazo, o que daria cerca de 3.070 min (36%) no pior caso. O ganho continua claro.
- A rodada deste head testou a develop `6cfa03ff01fefebadf907e0fa4762364c83f52ce`, e a develop já está em `8156bfea3`. O envio dos pareceres deste PR deve rodar a suíte inteira; é o comportamento esperado, não sinal de defeito.

### Segurança do pipeline (evidência para o parecer de segurança)
Permissões, segredos, ações fixadas e nome do check exigido não mudam. Os valores novos em comandos vêm de `git merge-tree`, de `git rev-list` e de ids de run devolvidos pela API; não há interpolação nova de texto do autor.

### Ferramentas
`python3 -m unittest tests/test_ci_workflow.py`: 91 testes, OK. Duas sondas locais (envio vazio e quatro pareceres). `actionlint` e `zizmor` faltam nesta máquina; no CI rodam no job `bateria (passos)`, verde neste head. A suíte e a mutação são as do CI. A espera e o `merge-tree` do passo não foram observados num envio só de parecer no GitHub; aqui, só com `gh` e `sleep` falsos.

## Custo e rollback

**Custo (`R-CUSTO`).** Sem custo novo: repositório público (conferido na API), runner padrão do GitHub, sem runner, serviço, cache ou artefato novo. Em repositório privado, a espera contaria minutos, abaixo de repetir as 10 partes.

**Se o reaproveitamento errar** (envio passou sem a suíte com código ou develop diferente da testada):
1. **Na hora, num PR:** commit vazio (`git commit --allow-empty`) e push comum. Reproduzido neste head: `provada=false` sem consultar a API, e a suíte roda. Fechar e reabrir o PR também desliga o reaproveitamento. "Re-run all jobs" não serve: repete o mesmo evento.
2. **De vez:** `git revert -m 1 <merge do PR 2015>` numa branch `melhoria/*`, com PR para a develop. Toca o `ci.yml` e o `scripts/ci-reaproveita.py`: pede os pareceres e o rótulo do dono. O revert volta também a comparação com a base do evento, que pode estar velha.
3. **Achar o erro:** o resumo do job `arvore` cita o head e o run usados.

**Depois da junção.** Medir no GitHub (envios só de parecer com e sem espera) e atualizar `docs/devops/ci-tempos.md`, que ainda descreve o comportamento anterior, em entrega própria. Não é condição deste PR.
