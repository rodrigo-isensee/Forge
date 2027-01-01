---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-pronto-nome-com-espaco
commit: a9f7b4d72bb8a72aa213df6f2551d151cddd82ef
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: pronto rápido com nome de arquivo com espaço (v052 E900.1598, PR 2072)

## Gatilhos
Gatilhos: nenhum

Parecer pedido no brief: o comando vai para o pré-envio dos projetos que usam o Forge.

## Achados
- A1 (recomendado) stacks/python/pronto.md:9 · não explorável: comando que o próprio projeto juntou à linha `rapido` e usa curinga do shell pode deixar de conferir e sair 0 (S5). Avisar no `pronto.md` das duas stacks e no fragmento do changelog: comando próprio vai em linha separada do pre-push.local

## Sondas
- S1 · 21 nomes que o git não põe entre aspas (espaço, traço na frente, colchete, curinga, cifrão com parênteses, crase, ponto e vírgula), nas 2 stacks, em bash e dash · espera: um argumento só, sem efeito · obtido: um argumento só, com `./` na frente, rc=0, nenhum efeito
- S2 · 6 nomes que o git põe entre aspas (aspa dupla, barra invertida, tabulação, quebra de linha, CR, quebra de linha seguida de opção), cada um sozinho · espera: barrar · obtido: rc=2 nas 2 stacks e nos 2 shells, igual à base
- S3 · pre-push.local com a checagem de PATH da proposta K152, sem cada ferramenta, sem o git e sem todos, base e head · espera: mesma recusa · obtido: rc=1 nos dois, com os mesmos nomes, nenhuma ferramenta chamada
- S4 · pre-push.local do modelo deste head, sem a checagem de PATH, sem cada ferramenta e sem o git, base e head · espera: barrar · obtido: rc=1 em todos
- S5 · comando novo + laço em `scripts/*.sh` com `[ -e "$f" ] || continue` · espera: o arquivo conferido, como na base · obtido: nenhuma chamada, rc=0
- S6 · comando novo + `checa ./scripts/*.sh`, sem laço · espera: conferir ou barrar · obtido: o curinga chega literal e a ferramenta barra, rc=2; com `set +f` antes, confere, rc=0

## Detalhe dos achados
Aprovado. O comando entregue fica mais forte que o da base, e o resto da linha não mudou.

**Nome hostil.** O nome sai de uma substituição de comando, e o shell não reinterpreta esse resultado: nada nele vira comando (S1). O `./` impede que vire opção, e o separador só de quebra de linha impede que um pedaço depois do espaço perca o `./`. Na base, o nome com colchete e o nome com espaço no começo passavam com rc=0 sem o arquivo mudado ser conferido; no head, os dois são conferidos.

**Nome entre aspas.** Falha fechado (S2): o caminho recebido não existe, e a ferramenta reprova. Essa garantia depende da ferramenta, como antes, e este PR não a muda.

**Checagem de PATH.** `set` e `readonly` são internos do shell e passam; cada trecho seguinte segue lido pela primeira palavra (S3). A checagem ainda é a proposta K152, não aplicada no modelo deste head; sem ela, o `set -e` barra a ferramenta ausente (S4).

**A1.** Severidade informativa, esforço P, dono: o autor do PR. Não há atacante: só o próprio projeto muda a linha `rapido`. Não bloqueia. O aviso só na descrição do PR não basta como lugar único, porque quem mantém um projeto lê o changelog e o `pronto.md`, e este PR manda refazer ali o ajuste do projeto. Na leitura deste head, a descrição também não trazia o aviso.

## Provas
- Testes do diff e da checagem de PATH (`tests.test_stack_python` e `tests.test_prepush_k152`): 33 testes, OK.
- As sondas usaram ferramentas falsas que anotam cada argumento e reprovam caminho inexistente.
- ci: a9f7b4d72bb8a72aa213df6f2551d151cddd82ef verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Não verificado: as ferramentas reais de lint, formatação e tipos (não há na máquina) e shells além de bash e dash. `gitleaks` não está no PATH; a leitura do diff não achou segredo.
