---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-rede-neutra-resto
commit: 046a2774df333940fae0af10f7b6d047728f9c6b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1015 (PR 1994)

## Achados
- A1 (recomendado) bin/forge_sempre_atual.py:911 · na abertura, o aviso passa pelo `resumo`, que corta em 160 caracteres: com uma chave o `git config --global` ainda aparece; com duas ou mais, some, e fica sem o comando que o PR promete. Sugestão: pôr o que fazer antes da lista de chaves.
- A2 (recomendado) bin/forge-atualizar:261 · remoto fora de http, https, ssh e arquivo (`git://` ou ajudante próprio) deixa de ser buscado, e sem chave trocada o `forge atualizar` não diz nada (reproduzido com `git://`); o changelog não conta. Sugestão: uma linha na falha e no changelog.
- A3 (recomendado) bin/forge_sempre_atual.py:152 · a recusa do endereço trocado vale só para `fetch` e `ls-remote`, e a docstring não diz que a leitura local depende de uma busca aceita antes. Na abertura a ordem garante isso; quem reusar a função precisa saber. Sugestão: dizer na docstring.

## Parecer
Aprovado, sem bloqueante. As duas ferramentas buscam a develop com o ssh, a credencial e o proxy do usuário, e a função de rede que já existia é reusada sem mudança.

afrouxamento real: não. Nenhum controle fica mais fraco: ganchos, vigia e manutenção da cópia seguem desligados, a busca segue sem descer ao repositório aninhado (a opção agora vem da função comum), a lista de protocolos de quem chama segue valendo e há duas recusas novas (config ilegível e endereço trocado).

**`git_da_copia`**
- Passa: a rede do usuário, inclusive o apelido de endereço da config dele; a develop pelo nome inteiro, sem o mapa de branches da cópia; a leitura local.
- Para: config que não se lê e qualquer `url.<endereço>.insteadOf` da cópia (local, incluída ou de worktree), mesmo a que não alcança o `origin`. É mais estrito que o necessário, mas falha fechada e simples.
- Mensagem: diz o motivo e o `git config --global`. No `forge atualizar` sai inteira; na abertura, ver A1.

**Muda para quem usa.** Concordo que a chave gravada só na configuração do projeto deixe de valer na busca: é o objetivo do conserto e é o que as outras ferramentas já fazem. O changelog conta, com o que fazer. Falta só o caso do A2.

**Serve ao `scripts/ci-local`?** Sim, para a busca. O item seguinte precisa: montar as próprias referências por nome inteiro com `--refmap=` (a constante daqui é só da develop); buscar antes de qualquer leitura local (A3); passar o ambiente devolvido ao processo, sem o somar ao `os.environ`, porque há valores em bytes; e conferir os filtros da cópia antes do `worktree add`, que esta função não confere (a abertura o faz em `config_recusada`).

**Specs antigas**
- `v047-sempre-atual-29.json` e `v049-abertura-confere-projeto-2.json`: só acompanham a linha mudada; guarda e teste são os mesmos.
- `v049-atualizar-grava-git-neutro.json`: a guarda de `forge_versoes.git` perdeu o teste da busca, com razão, porque a busca do `forge atualizar` não passa mais por ali; a troca de branch segue provada. O teste da busca continua na suíte, e a opção que ele confere tem mutante na função comum (`v049-git-lido-sem-programa-da-copia.json`). A guarda da busca da abertura segue provada pelo mesmo teste.

**Provas**
- `python3 -m unittest -q tests.test_rede_neutra_resto`: 15 testes, OK. Cada isca é conferida antes com o git comum, então o caso não passa por montagem errada.
- As cinco specs do diff passaram na mutação do CI; suíte e catraca verdes. Pendente só o check que espera este parecer.
- A1 e A2 saíram de sonda em repositórios descartáveis, com a montagem do próprio teste.

- ci: 046a2774df333940fae0af10f7b6d047728f9c6b verde
