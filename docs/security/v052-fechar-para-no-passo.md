---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-para-no-passo
commit: 3cdd2ea7cd0c81ea02953f38880306c390bee1dd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, E900.1579 (PR 2068)

Aprovado, com duas recomendações que não bloqueiam. Nos 16 arranjos de arquivos de configuração que comparei com a base, nenhum gancho que rodava deixou de rodar, e três que falhavam passaram a funcionar. A pasta de `--raiz-pedidos` não decide parecer, e nenhuma parada sumiu.

Gatilhos: nenhum da lista fixa; revisão pedida porque `bin/forge-fechar` envia a marca e decide o merge.

- ci: 3cdd2ea7cd0c81ea02953f38880306c390bee1dd verde

## Achados
- A1 (recomendado) bin/forge-fechar:2574 · não explorável: resta um caso de configuração pessoal do próprio operador em que a cópia da marca não repete o gancho da cópia de origem. É igual na base, este PR não o cria nem o piora; detalhe relatado à parte. Vira cartão.
- A2 (recomendado) bin/forge-fechar:3119 · não explorável: `tirar_as_corrigidas` lê o pedido sem a pasta de `--raiz-pedidos`. Com dois pedidos divergentes, pode também poupar uma busca necessária, não só deixar um aviso a mais; o `forge-check pr` então recusa. Passar a mesma pasta.

## Respostas às perguntas
1. **Algum gancho deixa de rodar na cópia da marca?** Não por causa deste PR. Comparei o gancho que roda no envio da cópia de origem com o que roda no envio da marca, na base e no head. No head, 14 dos 16 arranjos coincidem; na base, 11. Os três ganhos são o arquivo do sistema ignorado (`GIT_CONFIG_NOSYSTEM` em `1` e em `true`) e o segundo arquivo global. Os dois que ainda diferem são do mesmo caso, o A1, com resultado igual na base.
2. **`--raiz-pedidos` pode fazer um parecer falso ser aceito?** Não achei como. A busca só extrai do pedido identificadores de commit de 40 dígitos e traz objetos, sem referência nova, da origin ou da cópia `--principal` (`bin/forge-fechar:1037`, `3144-3158`). Quem decide segue sendo o `forge-check pr`, chamado com a mesma pasta de antes (`bin/forge-fechar:3200`), que recusa com código 2 a pasta fora das permitidas (`bin/forge-check:14575-14582`).
3. **Alguma parada some ou muda de código?** Não. As duas recusas de `conferir_1c` têm as mesmas condições e saem por `die`, com código 1 (`bin/forge-fechar:2129-2135`); as quatro chamadas, diretas ou por `promovivel`, passam o passo e o contexto. Só muda o texto do P2.
4. **O corpo do PR descreve demais a corrida deixada de fora?** Não. Ele diz menos que o parecer já público de `docs/security/v049-fechar-trava-pr.md`, e a corrida pede três sessões do próprio operador na mesma máquina, sem ganho para terceiro. A releitura do PR antes do merge continua.

## Há afrouxamento real de controle?
**afrouxamento real: não.** A leitura dos ganchos ficou mais fiel ao que o git usa, e as demais guardas não mudaram. Os dois mutantes antigos só acompanham as linhas alteradas, com a mesma guarda.

## Provas
- `tests.test_fechar_para_no_passo` e `tests.test_fechar_marca_sem_worktree`: 17 testes, `OK`.
- `tests.test_fechar_busca_pareceres`: 12 testes, `OK`.
- Comparação dos ganchos: 16 arranjos de arquivos do sistema, globais (o principal e o segundo), incluídos e local, em repositórios descartáveis das classes do projeto.
- Suíte e mutação das três specs do diff: verdes no CI do commit revisado.

## Não verificado
- A pasta de ganchos definida por variável de ambiente: a proteção da sessão recusou a sonda, e ela não foi feita. Por leitura, a linha nova não conta esse escopo, como a antiga.
- A2 vem de leitura do código; não o reproduzi.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e das funções que ele chama, a comparação acima e os testes citados. Nada rodou contra o repositório real.
