---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-destino-conferido
commit: d5b9136b14399f0f942e9ebdfd3e758323363007
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, volta de versão com destino conferido (E900.475, PR 1815)

## Achados
- A1 (bloqueante) bin/forge-voltar-versao:87 · A conferência não cobre todo destino que a cópia grava: um caso reproduzido no head passa por ela, e a promessa do cabeçalho (linha 10) não se cumpre. Detalhe só no relatório reservado. Corrigir com teste e mutante.
- A2 (recomendado) bin/forge-voltar-versao:143 · Com a `develop` aberta em outra worktree, o `switch` para a base falha, o `branch -d` também, e a branch criada pela volta fica (reproduzido). O recado não diz, e a próxima tentativa para em "já existe". Soltar o HEAD com `switch --detach` antes do `-d`.
- A3 (recomendado) bin/forge-voltar-versao:223 · A primeira conferência lê a branch atual, mas a cópia parte da `develop`. Atalho só na branch atual recusa uma volta que na base saía 0 (reproduzido). Conferir a árvore da base, ou o recado sugerir ir para a `develop`.

## Parecer
**Reprovado** pelo A1. O desenho está certo: planejar sem gravar, recusar antes de trocar o plugin e conferir de novo na branch nova. Falta fechar um caso do próprio objetivo do item. A2 e A3 não bloqueiam.

afrouxamento real: não. A volta só ganhou paradas; nenhuma regra, asserção ou guarda saiu.

- ci: d5b9136b14399f0f942e9ebdfd3e758323363007 verde

Run 51942482079: as 10 partes da suíte, a instalação e a mutação das 3 specs do diff verdes. O caso do A1 não tem teste, por isso o CI não o acusa.

### A conferência cobre todo arquivo que a volta copia, nos dois momentos?
- **A lista, sim:** a conferência e a cópia usam a mesma função, `planejar`; nenhum arquivo é copiado sem passar por ela.
- **Os dois momentos, sim:** antes de trocar o plugin e de novo na branch nova, antes da cópia.
- **O lugar final da gravação, não em todo caso:** A1.

### Alguma volta que hoje funciona passa a ser recusada?
Sim, duas, reproduzidas com a base saindo 0 e o head saindo 1:

| Caso | Avaliação |
|---|---|
| Arquivo de `.forge/` que é atalho versionado para outra pasta do próprio projeto | Consequência direta da regra do item; o recado diz como resolver. Vale citar no corpo do PR |
| Atalho só na branch atual, ausente da `develop` | Recusa desnecessária: A3 |

Seguem funcionando: atalho que fica dentro de `.forge/`, arquivo que não seria copiado e atualização ainda não mesclada (testes do PR).

### A branch da recusa é apagada só quando a própria volta a criou?
Sim. Se ela já existia, a volta para antes, sem tocá-la, e o `-d` não força nada. O contrário falha num caso: a criada pela volta pode ficar (A2).

### Os recados dizem o caminho, a causa e o que fazer?
Sim nas duas recusas, com os nomes escapados e com o que mudou ("Não mudei nada" ou "Só o plugin voltou"). A lacuna é a do A2.

### O que foi conferido
- Os 4 módulos de teste da volta de versão no head: 40 testes verdes aqui.
- Oito sondas em repositório descartável, base contra head.
- As specs antigas de mutante só acompanham as linhas mudadas; as guardas e os testes são os mesmos.
- Tamanho e escopo: um comportamento só, dentro do limite por item.
