---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-confere-projeto
commit: fb85981ea1edade8bdbd643c170d057eeb04329c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049 (E1.4036, PR 1825, volta E1.4031)

- ci: fb85981ea1edade8bdbd643c170d057eeb04329c verde

Run 52011201803: suíte 10/10, instalação, mutação das duas specs do diff e teto de pulados; run 52011201827: catraca. Pendente só o check `bateria`, que espera o parecer.

Delta lido: de bf6fa8b25d67f3da6ed82cb58fe9fd503135f795 até o `commit:` acima, só código, testes, README e changelog.

## Achados
- A5 (recomendado) bin/forge_sempre_atual.py:902 · subpasta com um `.git` próprio que não é repositório (pasta vazia): a base preparava a branch pela raiz; o head recusa e nada registra, porque a subpasta não tem `.forge/versao`. Caso raro, reproduzido. Citar entre os limites do corpo do PR

## Parecer
Aprovado. O bloqueante da rodada anterior fechou, com prova, e o A5 não segura o PR.

### Achados da rodada anterior
| Achado | Estado | Prova |
|---|---|---|
| A1, subpasta sem a branch | fechado | a raiz vem de `copia_de_trabalho` e todo git do projeto roda nela; a sonda abaixo dá o mesmo na base e no head |
| A2, causa errada no aviso de versão parada | fechado | `hooks/doutor.py:234` pula as linhas `falhou:modelo`; o teste novo cobre a causa sem falha e a falha real anterior à linha do modelo, e passou aqui |
| A3, motivo só no registro | nas ideias | ABERTURA-DIZ-QUEM-FICA-SEM-BRANCH |
| A4, README | fechado | o parágrafo de atualização diz quem fica sem a branch, onde está o motivo e o comando à mão |

### Mesma abertura, base e head
Sonda no mundo dos testes, com o plugin a subir da 0.47.0 à 0.47.2. Cada linha foi rodada com escopo de projeto e de usuário, na base e7d5f2d2 e no head.

| Pasta aberta | Base | Head |
|---|---|---|
| raiz | 1 branch, sem falha | igual |
| subpasta | 1 branch, sem falha | igual |
| worktree | 1 branch, sem falha | igual |
| subpasta da worktree | 1 branch, sem falha | igual |
| subpasta com `.git` vazio (A5) | 1 branch, sem falha | nenhuma, sem registro |

### Limites no corpo do PR
Estão claros: quem deixa de ganhar a branch, o comando à mão, a linha repetida a cada abertura e os dois casos em que o registro foge do esperado (ramo sem `.forge/versao` e `.git` que não se resolve sem `origin`). Os dois batem com a leitura do código. Falta só o caso do A5.

### Checklist do delta
- Reuso: usa as duas regras de `hooks/_comum.py`, sem regra paralela.
- A saída de erro fica fora só nas leituras locais; `fetch`, `ls-remote` e `worktree add` seguem com o texto do erro no registro.
- Testes: rodei `ConfereOProjeto`, o teste novo de `test_doutor.py` e a classe `Buscar`, 16 testes, todos verdes. O dublê de `Buscar` só ganhou a conferência nova; nenhuma asserção mudou.
- Mutação: a do CI, com as duas specs verdes. Cada condição nova tem mutante declarado.
- O changelog e o README dizem o mesmo que o código.

Não verificado: submódulo, pasta git separada e worktree com caminho relativo, conferidos só pela leitura de `diretorio_comum`. O alcance da conferência é da segurança.
