---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-ensaio-mostra
commit: 39df36a96c5c8f5d7aa7c2fedf41f170645c98da
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, E900.1559 (PR 2066)

Aprovado, com uma recomendação. O ensaio do fechamento mostra os cartões do corpo do PR e as cópias que a limpeza apagaria. Não achei caminho em que ele apague, e as conferências da rodada real são as mesmas de antes.

Gatilhos: nenhum da lista fixa; revisão pedida porque `bin/forge-fechar` apaga cópias e branches.

- ci: 39df36a96c5c8f5d7aa7c2fedf41f170645c98da verde

## Achados
- A1 (recomendado) bin/forge-fechar:1213 · não explorável: a cópia com quebra de linha no nome pode sumir da lista do ensaio ou sair como duas linhas; o total ainda a conta e a rodada real não usa a lista. Escapar o nome (`printf %q`) na chave e na linha impressa.

## Sondas
- S1 · função `diz` isolada, pasta `a` já dita e depois pasta `a<quebra>b` · espera: uma linha `sairia:` para cada · obtido: nenhuma linha para a segunda

## Respostas às perguntas
1. **O ensaio pode apagar, também com erro?** Não achei como. A única função que apaga cópia sai antes de qualquer escrita (`bin/forge-fechar:1231`); a remoção da branch local e a da remota ficam no ramo que o ensaio não alcança (`bin/forge-fechar:1475`, `1528`); o `forge-copia` recebe `--seco` nas duas chamadas (`bin/forge-fechar:1439`, `1590`). Erro de leitura para com 1 ou faz a cópia constar como `fica`.
2. **Nome de cópia e texto do PR viram comando?** Não. O nome vai sempre como argumento entre aspas, e o texto do PR só entra como dado: o ID do cartão passa pela forma fechada de `cartoes_do_corpo`, a mesma da rodada real, e o que foge dela sai num aviso sem caractere de controle.
3. **O ensaio roda programa definido na config de outra cópia?** As leituras passam pela função `git` do script (`bin/forge-fechar:252-313`), que desliga monitor de arquivos, ganchos, filtros, busca preguiçosa e transporte, e o `status` não entra em submódulo. No `forge-copia`, a cópia com config fora da lista permitida fica sem `status`. É a proteção que a rodada real já tinha; o ensaio passa a usá-la, sem caminho próprio.
4. **Sair com 0 sem prova de merge quando não há cópia?** Aceitável: nada é julgado nem apagado, a saída diz que a prova não foi conferida, e a rodada real segue exigindo a prova.
5. **A busca acrescenta objetos ao repositório?** Sim, só objetos, sem referência nova, e só do servidor conferido. É a busca que a rodada real já fazia.

Uma observação sobre comportamento anterior a este PR foi relatada à parte, fora deste documento.

## Há afrouxamento real de controle?
**afrouxamento real: não.** A prova de merge saiu do corpo do script para uma função com as mesmas condições (`bin/forge-fechar:1606-1614`), e as conferências de cada cópia não mudaram de critério. As três specs de mutantes antigas só acompanham as linhas que mudaram, sem perder mutante.

## Provas
- `tests.test_fechar_ensaio_mostra`: 14 testes, `OK`. Comparam a árvore antes e depois do ensaio e, em cenários de limpeza, o que ele lista com o que a rodada real apaga.
- `tests.test_fechar_git_neutro`: 51 testes, `OK`.
- Suíte e mutação das specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e das funções que ele chama, a sonda acima em pasta descartável e os testes citados. Nenhuma exploração foi montada, e o script não rodou contra repositório nem cópia reais.
