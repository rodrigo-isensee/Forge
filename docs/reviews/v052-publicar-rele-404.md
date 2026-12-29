---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-rele-404
commit: d6bd8808097acb6d6d6f844c72377e61cf93e264
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v052, PR 1920 (E900.556, parecer da E900.567)

## Achados
- A1 (recomendado) bin/forge_pareceres.py:655 · `contas_aceitas(raiz)` roda dentro do laço e chama o git a cada comentário do PR. Com o `gh` falso, a busca levou 0,1 s sem comentários, 0,41 s com 10 e 1,57 s com 50. Leia as contas uma vez antes do laço, como faz o `recusar_troca`.
- A2 (recomendado) bin/forge_pareceres.py:661 · Só a falha do `gh` na busca tem teste e mutante; a lista fora do contrato (item que não é objeto, id que não é número) não tem. O código está certo: na sonda, o reprovado saiu nos três formatos ruins. Falta o teste que segure isso.

## Parecer
Aprovado. O PR faz o que a E900.556 pede: a releitura do comentário recém-criado se repete só no HTTP 404 e com teto, o comentário idêntico que ficou sem status é aproveitado, e a mensagem de erro diz o método e a rota. São 59 linhas novas num arquivo de código, dentro do teto de tamanho. Os dois achados não seguram o merge.

afrouxamento real: não. Nenhum status nem registro sai sem comentário relido e comparado, e texto diferente segue recusado na primeira leitura que responde. O que a develop recusava e agora passa é só o 404 passageiro da releitura, e passa depois de lido e conferido. O 404 em escrita e nas outras leituras continua recusando na hora. O rótulo é pedido porque o arquivo é protegido, não por perda de controle.

### Os pontos do brief
**1. Os 12 casos do desenho têm teste e mutante?** Sim. São 13 testes (o caso 5 tem dois) e 18 mutantes em três specs, com pelo menos um mutante para cada caso. Os três jobs de mutação das specs do diff estão verdes no head.

**2. O segundo teste do caso 5 prova o que promete?** Sim, no que o nome dele diz: chamada sem rota do repositório mantém o nome antigo. O caso que importa é a branch chamada `repos/x` num `gh pr list`, que sem a guarda do `api` sairia como rota; há mutante para essa guarda, e o teste o derruba. O limite: ele chama `chamada()` direto, não o `gh()`. A ligação entre as duas é provada pelo primeiro teste do caso 5, com um 404 num POST, e uma sonda com `gh api user` em erro mostrou o nome certo na mensagem.

**3. O aproveitamento abre alguma brecha?** Não encontrei.
- **Reprovado não vira aprovado:** com um comentário aprovado sem status no PR e um reprovado já publicado no commit, o aprovado seguiu recusado (sonda). No código, o `recusar_troca` roda antes da busca.
- **Um comentário por status:** o que já tem status do commit não é aproveitado, então a regra do comentário repetido continua valendo. O texto traz o `commit:`, e por isso o de outro commit não é idêntico.
- **Interrupção depois do registro:** com 404 no primeiro status, o segundo comando usou o mesmo comentário e completou o registro que tinha ficado sem status (sonda). Antes, esse registro órfão ficava para trás.
- **Aproveitado que não se lê mais:** passa pela mesma releitura, recusa no teto e não grava status (sonda).

**4. O `gh` falso mudou sem afrouxar teste antigo?** Sim. Ele passa a dar um id por comentário e a listar os comentários; nenhuma asserção existente foi alterada.

### O que foi conferido
A revisão teve duas passagens do mesmo papel, porque a publicação da primeira falhou por disputa do caminho do arquivo.
- **Primeira passagem:** `tests.test_publicar_releitura` e `tests.test_forge_pareceres` (263 testes, todos verdes), as medidas de tempo do A1 e as seis sondas sobre o `gh` falso do PR.
- **Segunda passagem, a que assina:** o diff inteiro e o código em volta, as três specs de mutantes, o resultado do CI e `tests.test_publicar_releitura` (13 testes, todos verdes). As sondas, as medidas e os testes de `tests.test_forge_pareceres` não foram repetidos.
- **CI do head:** suíte, mutação, instalação e conferência da catraca verdes.
- **Não verificado:** a publicação contra o servidor real, a duração real do atraso e o log da mutação, mutante a mutante (só o resultado dos jobs foi lido).

- ci: d6bd8808097acb6d6d6f844c72377e61cf93e264 verde
