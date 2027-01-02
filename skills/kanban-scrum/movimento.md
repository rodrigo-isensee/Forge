# O movimento no quadro: casos de borda

Detalhe do `forge-check movimento` (resumo em `SKILL.md`, seção "Histórico"). Além de gravar a linha do histórico, ele move a linha do cartão para a seção de destino no `KANBAN.md`:

- Cartão sem linha no quadro nasce na seção de destino.
- Na mesma coluna, a Obs. soma: o motivo na frente e, atrás, o que já havia (um `depende de` antigo segue valendo); o custo fica só no histórico.
- Retrabalho (achado de review ou QA): o histórico registra `Code review -> Em andamento` no pai e `Entrada -> Em andamento` nos cartões de bug.
- Coluna que não está no `KANBAN.md` (fora "Sem credencial", "Conferência" e "Review"; `—` só no `--de`) sai com rc 1 e nada é gravado.
- Ao parar o cartão ("Aguardando o dono", "Sem credencial", "Bloqueado", "Aguardando sua validação"), o motivo ganha `custo do trecho: <N> tokens` (lido das transcrições locais, do último movimento até agora) e, no "Pronto", `custo total`; sem transcrição na janela sai `lacuna`, nunca 0.
- Cartão com o ID em mais de uma linha do quadro recusa (rc 1, "ID em N linhas", com as seções) e nada é gravado: deixe uma linha só e repita.
- Vários cartões numa chamada (`forge-check movimento A B --de X --para Y`): todos são conferidos antes de gravar o primeiro, e qualquer recusa deixa tudo como estava; com mais de um, cada cartão precisa estar no quadro (cartão novo: `--de —`), e o `--titulo` não vale.
- Cabeçalho e separador da tabela nunca contam como cartão, nem linha de outra largura ou fora de tabela.
- Quadro com byte UTF-8 inválido não é reescrito.
- Estado sem seção de mesmo nome vai à seção que o estado mapeia (como no `kanban --gerar`); sem ela, a "Bloqueado".
- Se não move, avisa, e o histórico fica gravado.
- O `·` do `--titulo` vira `-`.
- Para "Aguardando o dono", o `--motivo` leva a classe na Obs: `--motivo "dono: <main|custo|trava|escopo>; origem: ...; ação: ..."`. O PR para a `main` é `dono: main`; aceite de risco e rótulo `afrouxa-regra`, `dono: trava`. Sem a classe (só a Obs vale; o título não), o `forge-check proximo` devolve o cartão como passo do Jarvis, que decide pela recomendação e registra (O4-PROXIMO-SO-DO-DONO).
