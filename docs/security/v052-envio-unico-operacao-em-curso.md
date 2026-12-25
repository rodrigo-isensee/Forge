---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-operacao-em-curso
commit: 3ef351a17f3917335544063c127f7f340c3bb66d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, PR 1758 (parecer da E900.185)

Gatilhos: controles do Forge (envio de parecer, `R-REVIEW` e `R-VERIFY`)

afrouxamento real: não. Contra a develop, o comando só ganha recusas (`bin/forge-enviar-pareceres:71-79`, `:84` e `:105`). As conferências de autoria, de documento único, de parecer que falta e de índice seguem iguais, e o envio também. `bin/forge_pareceres.py`, `bin/forge-check` e os hooks não mudam.

## Achados
- A1 (recomendado) bin/forge-enviar-pareceres:76 · não explorável: num repositório com refs em `reftable` (não é o padrão), as marcas de cherry-pick e de revert de um commit só não são arquivo, e a conferência não as vê. Nenhum conteúdo se perde. Correção: ler também essas duas com `git rev-parse -q --verify`.

## Sondas

## As perguntas do brief
1. **Entre a segunda conferência e a junção, ainda pode desfazer trabalho alheio?** Só num resto muito estreito. A conferência da linha 105 vem logo antes do `cherry-pick`, sem rede no meio; antes, a janela incluía todas as consultas ao PR. Conferir e juntar não são um passo atômico, então uma sequência começada nesse instante ainda seria abortada. Nas sondas, com o índice limpo, o que se perde é a marca da operação: a branch volta ao mesmo head e o arquivo mudado fora do índice fica. Resto aceitável, sem achado.
2. **A recusa pode prender o envio para sempre?** Não. A marca velha recusa até alguém a tirar, e a mensagem diz qual é. Nas sondas, `--quit` do cherry-pick ou do rebase tirou a pasta de marca vazia, caso em que `--abort` falha. O `git status` não cita a pasta `sequencer` vazia, mas o nome dela sai na recusa. A receita mantém o envio comum, um por vez, como saída.
3. **A leitura usa caminho ou configuração que o projeto controla?** Não de modo que mude o resultado. O caminho vem de `git rev-parse --git-path`, pelo leitor `git_lido`, que ignora as variáveis `GIT_*` herdadas e os apelidos da cópia. Nas sondas, apelido e pasta de hooks postos na configuração da cópia não esconderam a marca. Da marca só se testa a existência: nada é aberto nem executado, e link quebrado conta. Sem leitura, recusa (`:74-75`).
4. **Há afrouxamento real?** Não, como dito acima.

## Detalhe do achado
- **A1:** severidade informativa, esforço P, dono: o autor do comando. É limite do controle novo, não regressão: na develop não há conferência nenhuma. Não bloqueia porque o formato não é o padrão, a operação é da própria pessoa na própria cópia e só a marca se perde. Merge, rebase e sequência de vários commits são vistos nos dois formatos (merge e sequência por sonda; rebase por leitura).

## Provas e ferramentas
- Rodado aqui: `tests/test_pareceres_envio_unico.py` (30 testes, OK) e sondas em repositórios de brinquedo, sem rede: os dois formatos de refs, cópia principal e worktree, marca velha, configuração da cópia e junção com operação alheia.
- A marca é a da própria worktree: operação parada numa não recusa a outra.
- Mutação e suíte: só no CI, verdes no head revisado.
- Não verificado: o uso num PR real.
- Riscos aceitos: nenhum.

- ci: 3ef351a17f3917335544063c127f7f340c3bb66d verde
