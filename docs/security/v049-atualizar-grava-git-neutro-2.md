---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-grava-git-neutro-2
commit: f0df83159c510e5d1d4d69c88c179fabe4fbf5c6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v049-atualizar-grava-git-neutro-2 (PR 1756, E1.3968)

**Veredito:** aprovado, com uma recomendação que já vinha do PR 1738. O código é o mesmo que foi aprovado lá, e as sondas refeitas neste head confirmam o resultado.

afrouxamento real: não. A volta passa a aceitar uma pendência que antes recusava, a do submódulo registrado que só está em outro commit, e não toca nele. As outras pendências testadas seguem recusadas, e falha de leitura do git agora para o comando. Nenhum teste, limiar ou mutante saiu; os cinco mutantes alterados mantêm a guarda.

## Gatilhos
Gatilhos: execução de comando do git em pasta de projeto, no fluxo de atualização.

## Achados
- A1 (recomendado) bin/forge-voltar-versao:76 · não explorável: o arquivo com `skip-worktree` ou `assume-unchanged` volta no disco e fica fora do registro, e a mensagem final não diz isso. Igual na base. É o A8 do parecer do PR 1738. Listar esses nomes na mensagem final.

## Sondas

## Detalhe dos achados
**1. O diff é o mesmo do PR 1738?** Sim, por medida. Comparei `f0b87856..741646f9b` (sem os pareceres) com `2ebde302d..f0df83159`: 1.635 linhas em cada um. Só diferem:
- o nome do fragmento novo do changelog, com o mesmo texto;
- em `bin/forge-testes`, a posição dos dois trechos e uma linha vizinha, que veio da develop;
- os identificadores de versão de `bin/forge-testes` e `tests/test_testes_tocados.py`, que a develop também mudou.

**2. As gravações seguem sem executar o que o projeto define?** Nos submódulos registrados, sim. Os filtros e ganchos do próprio projeto continuam valendo na gravação, como na base, e o PR não promete o contrário.
- Os testes do diff conferem antes que a isca funciona com o git comum e depois que o comando do Forge não a aciona: na gravação, na troca de branch, no conflito, na busca e na volta.
- Sonda própria, com a config do projeto mandando a busca descer ao submódulo por três chaves: na base ela desceu e falhou; no head não desceu e concluiu.
- Sonda própria, com programa externo de comparação na config: a conferência nova do índice (`bin/forge-voltar-versao:81`) não o rodou, e o resultado dela não mudou.

**3. A volta atrás funciona se parar no meio?** Sim, sem perda. Interrompi a volta em cada chamada do git, antes e depois de o git rodar, no head e na base:

| Onde parou | O que acontece ao rodar de novo |
|---|---|
| Atualização não mesclada, 10 chamadas | conclui e volta à branch de antes, em todas |
| Já mesclada, até a criação da branch da volta | conclui |
| Já mesclada, da criação da branch em diante | recusa sem mudar nada e diz o motivo: há mudança por salvar, ou a branch da volta já existe |

Em nenhum corte as branches que já existiam mudaram, e o ponto de retorno só é marcado como usado no fim. No último caso a pessoa precisa resolver a branch da volta à mão; é o mesmo comportamento da base. Atualização que para dentro da migração: com o resto dela na cópia, a volta recusa; com a cópia limpa, conclui.

**4. A develop que entrou depois afeta isto?** Não. De `f0b87856` a `2ebde302d`, nenhum dos cinco arquivos de atualização mudou fora deste PR, nem os módulos do Forge que eles importam. Em `bin/forge-testes`, as regras novas da develop ficaram. A develop que avançou depois da base também não toca nesses arquivos, e a junção com ela sai sem conflito.

**A1.** Severidade informativa: nada se perde nem se expõe, e só quem pôs a marca passa por isso. Esforço P. Dono: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: leitura do diff inteiro de `bin/`; os dois módulos de teste do diff, 55 testes verdes aqui, no git 2.53.0; sondas em repositório de brinquedo, com a troca do plugin simulada, no head e na base. CI do PR 1756 no head revisado: suíte verde nas 10 partes, instalação e catraca verdes, e mutação verde nas dez specs do diff. A suíte e a mutação não rodaram aqui.
