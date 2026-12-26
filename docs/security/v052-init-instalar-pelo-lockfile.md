---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-init-instalar-pelo-lockfile
commit: cd66c31d3976cb19425281c22337f0dabe0089cf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.348 (PR 1785)

Aprovado, sem achados. O projeto passa a escolher qual comando do Forge aparece na dica de instalar, mas não escreve nem uma letra dele, e o `forge-init` continua sem executar esse comando.

Gatilhos: nenhum da lista; parecer pedido porque o texto é destinado ao gancho de envio do projeto.

- ci: cd66c31d3976cb19425281c22337f0dabe0089cf verde

## Achados

## Sondas

## Respostas às perguntas
1. **O projeto influi no texto do comando?** Não, só escolhe entre os que o Forge já traz. Do destino sai apenas a resposta "este arquivo existe?" (`bin/forge-init:73`), para nomes que vêm do `instalar.json` do Forge. O conteúdo do arquivo não é lido, e o texto sai sempre de `por_lockfile` ou de `comandos` do Forge (`bin/forge-init:74`).
2. **O comando novo que lê o destino muda o que é executado no init?** Não. O interpretador segue em modo isolado (`-I`), então módulo com nome conhecido na pasta do projeto não é carregado. O caminho do destino entra como argumento, não como código. O comando escolhido é só texto a gravar: nenhum gerenciador de pacotes roda no init.
3. **O `instalar.json` ilegível ou com aspa simples segue sem comando?** Sim. Ausente, quebrado, de tipo errado ou com aspa simples, inclusive dentro de `por_lockfile`, o comando fica vazio (`bin/forge-init:75-76`), o init termina com 0 e o arquivo gerado tem sintaxe válida.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma recusa, checagem ou asserção de teste saiu. O modo isolado e a recusa de aspa simples ficaram, e a recusa vale também para os comandos de `por_lockfile`. O gancho de envio do modelo não mudou.

## Provas
- Sonda em repositórios de brinquedo, com a proposta `docs/propostas/k152-pre-push.md` aplicada na cópia do modelo, como fazem os testes do diff: 10 destinos, cada um na versão da develop e na do PR. Entram conteúdo hostil no arquivo de travas, módulos e `instalar.json` do próprio projeto, nome de pasta com metacaracteres e com aspa, link, link quebrado e fila nomeada. O comando foi sempre um dos dois do Forge.
- Na comparação dos arquivos gerados, só o `.githooks/pre-push.local` difere da develop, e só nos destinos em que a escolha muda.
- 10 formas de `instalar.json` ausente ou inválido: comando vazio em todas.
- Gerenciadores de pacotes falsos no `PATH` e arquivos do projeto que deixariam marca se rodassem: nenhuma marca.
- `tests.test_prepush_k152`: 27 testes, `OK`, na cópia de revisão.
- Suíte (10 partes) e mutação da spec deste PR (6 mutantes): verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a sonda acima e os testes do diff. Suíte e mutação só no CI.
