---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: c8f3ae82c112a1e9c0d1db3ff873cdadc7b56852
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1213 (PR 2010, volta 2)

Aprovado, com uma recomendação. O A3 da rodada anterior está fechado. A volta 2 abre um caso raro em que o desfazer apaga o registro de outra worktree, sem apagar os arquivos dela e sem ganho para um atacante (A4).

Gatilhos: nenhum da lista (`R-SEGURANCA`).

Delta lido: `bin/forge-copia`, de `d3215c50fef5415bbdcff381852c8278fc06a691` a `c8f3ae82c112a1e9c0d1db3ff873cdadc7b56852`, com os testes e as specs de mutação dele.

- ci: c8f3ae82c112a1e9c0d1db3ff873cdadc7b56852 verde

## Achados
- A4 (recomendado) bin/forge-copia:409 · não explorável: reproduzido: se alguém remove a worktree durante a instalação e cria outra com o mesmo nome de registro, a parada apaga o registro da outra; os arquivos e a branch dela ficam. Em d3215c50f o registro ficava.

## Sondas

## Detalhe dos achados
- **A3 fechado.** Só a saída 0 do git desta chamada prova o registro e o conteúdo (`bin/forge-copia:551-552`). Quando outra criação entra antes, na mesma branch e no mesmo destino, o git desta chamada falha e o que é da outra fica. Prova: `DuasNoMesmoDestino.test_a_outra_na_mesma_branch_e_no_mesmo_destino_fica`, com recusa e com parada.
- **A4, severidade baixa.** Esforço P. Dono: autor do `bin/forge-copia`.
  - Causa: o registro é anotado pelo caminho e, no desfazer, sai sem nova conferência. Se o nome passou a ser de outra worktree, sai o dela.
  - Condição: durante a instalação, o mesmo usuário remove à força a worktree que está nascendo, cria outra com o mesmo nome de registro (no mesmo destino ou em outro lugar), e só então a criação é parada.
  - Por que não é explorável: quem faz isso já é o mesmo usuário e já pode apagar os mesmos arquivos. Não há fronteira de privilégio nem ganho.
  - Efeito: a outra worktree perde o registro, com o índice dela. A mensagem diz só que apagou o que criou.
  - Correção mínima: antes de apagar o registro, conferir que ele ainda é o desta chamada, por exemplo pela identidade da pasta dele, anotada na criação.

## Respostas às perguntas
1. **O desfazer nunca apaga o que é de outra criação ou de outro programa?** Quase nunca. Restam o A4 e o limite que o PR declara: o que outro programa grava na pasta depois que ela é desta chamada sai junto na parada.
2. **O sinal adiado é seguro?** Sim. O sinal que chega no primeiro passo fica pendente e vale assim que o git termina, e então o desfazer roda.
3. **E se o git travar no primeiro passo?** A ferramenta não sai por SIGTERM nem por Ctrl-C enquanto ele não terminar; não há prazo. É o limite declarado no PR, e afeta só quem roda o comando. Duas saídas foram reproduzidas:
   - termina só o gancho travado: o git falha, e tudo sai;
   - termina o próprio git: a pasta, o registro e a branch ficam, com aviso, para limpar à mão.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma recusa saiu e nenhuma regra protegida mudou. A busca do registro por caminho e por branch foi trocada pela saída 0 do git, prova mais forte no momento da criação. O que se perde com a troca é a conferência na hora de apagar, e o efeito disso é o A4. Três mutantes da busca antiga saíram com o código que guardavam, e há seis novos para as guardas atuais.

## Provas
- `tests.test_copia_criacao_desfaz` na cópia de revisão: 40 testes, `OK`.
- Quatro sondas próprias em repositórios fictícios: as duas formas do A4, repetidas no código da volta 1 para comparar, e as duas do git travado.
- Suíte e mutação: verdes no CI do commit revisado; só segue pendente o status que espera os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas e o teste do diff. Suíte e mutação só no CI.
