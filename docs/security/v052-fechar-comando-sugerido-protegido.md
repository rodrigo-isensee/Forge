---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-comando-sugerido-protegido
commit: c53296a45848a91a2a6e6f423559f4faeb40ed88
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.295 (PR 1791)

Aprovado, sem achados. Os comandos de conferência que o PR altera passam a sair com proteções que antes só valiam dentro do script. O que a limpeza apaga ou deixa não muda.

Gatilhos: controles do Forge (`bin/forge-fechar`, limpeza de cópias).

- ci: c53296a45848a91a2a6e6f423559f4faeb40ed88 verde

## Achados

## Sondas

## Respostas às perguntas
Escopo: os comandos que o PR altera, isto é, `status`, `ls-files -v`, `remote -v`, o do aviso de marca no índice e a leitura dos filtros.

1. **Colados num terminal, deixam de executar o que a config da cópia manda?** Sim, nas chaves sondadas com o git 2.53. O prefixo sai de uma função só (`bin/forge-fechar:955`), usada nos pontos alterados.
2. **Sobra chave de config ou variável que o prefixo não cubra?** Nesses comandos, nenhuma das sondadas executou programa. O filtro, que nenhuma opção do git desliga, é tratado antes: se a config da cópia o define, ou não se lê, sai a leitura dos nomes no lugar do `status` (`bin/forge-fechar:958-963`). O filtro que está só na config do usuário mantém o `status`, por decisão do PR, com teste próprio. O limite de versão do git está declarado no PR.
3. **Nome de arquivo ou pasta impresso continua escapado?** No comando, sim: a pasta entra por `%q` e os demais argumentos são literais do script. Nenhum nome de arquivo entra no comando.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Em relação à develop, nenhuma recusa saiu e a decisão de apagar ou manter a cópia é a mesma. As asserções trocadas nos testes acompanham a forma nova do comando, e as duas specs de mutação anteriores mantêm as guardas e os testes.

## Provas
- Sonda em repositório de brinquedo com cerca de 30 chaves de config que nomeiam programa, mais ganchos na pasta do clone: colados num terminal, os quatro comandos impressos não rodaram a isca. Controle: os mesmos quatro, na forma anterior, rodaram.
- Filtro definido por seis caminhos de config (por worktree, três inclusões condicionais, seção em maiúsculas e só a exigência): nos seis saiu a leitura no lugar do `status`, e a isca não rodou.
- Treze nomes de pasta com espaço, aspas, quebra de linha, caractere de controle e metacaracteres do shell: cada comando colado abriu a pasta certa e não rodou mais nada.
- Repositório aninhado com a própria config armada: o `status` impresso não a executou.
- `tests.test_fechar_limpar_clone`, `LimparClones` e `LimparSemMerge` de `tests.test_forge_fechar`: 78 testes, `OK`, na cópia de revisão.
- Suíte e mutação das três specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas acima e os testes do diff. Varredura de segredos não rodou localmente. Suíte e mutação só no CI.
