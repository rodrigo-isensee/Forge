---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-ci-local-rede-neutra
commit: 3f50e04f856647c4de7fedc2676f2d933966bab6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1059 (PR 1998)

## Achados
- A1 (recomendado) tests/test_ci_local_rede_neutra.py:185 · falta o caso da base que anda entre a leitura pelo `gh` e a busca. O script acerta (sonda), mas uma mudança futura que exigisse `origin/<base>` igual ao commit informado passaria nos testes. Sugestão: um caso com a develop do remoto à frente do informado.

## Parecer
Aprovado, sem bloqueante. O diff faz o que a etapa pede: a busca do PR e da base usa a rede do usuário, pela função que já existe e que não mudou.

afrouxamento real: não. Nenhum controle fica mais fraco: a recusa de PR de fork e a do `--publicar` seguem iguais; a base deixa de depender do que a cópia grava; a cópia que troca o endereço da busca ou define filtro passa a ser recusada. A busca sem tags não alimentava controle nenhum.

**A base é o commit que o GitHub informa.** Decisão certa, e simples: uma leitura a mais, sem custo.
- A cabeça é lida antes da base, e a base antes da busca. O ponto de partida comum sai de dois commits fixos, não de um nome que a cópia pode trocar.
- A base anda no meio: a informada é ancestral da nova, chega junto, e a conferência segue com ela (sonda).
- A base é reescrita no meio e a informada não chega: o script para, com a mensagem própria, antes de rodar qualquer passo e de publicar (sonda e teste).
- O `gh` não informa a base: o script para antes da busca (sonda).
- Base mais antiga que a atual não esconde arquivo do `--publicar`: a comparação só poderia ficar maior.

**A worktree temporária.** Criar sem arquivos, conferir os filtros de novo nela e só então gravar é a ordem certa: há config que só vale na pasta nova, e o teste prova isso. Cada passo que falha para o script, e a limpeza roda sempre.

**Os falsos de `tests/test_ci_local.py`.** Não enfraquecem os testes antigos: o `git` falso repassa cada comando ao mesmo `rodar` falso, com a mesma forma, e as conferências sobre busca, worktree e publicação seguem sem mudança. O `gh` falso só ganha a resposta da leitura nova. A proteção que esses falsos pulam é coberta pelo módulo novo, que roda o script inteiro com git de verdade.

**Tamanho e guardas.** 45 linhas novas no script, um comportamento, dentro do teto. As guardas novas têm mutante declarado e teste do ramo de falha.

**Provas**
- `python3 -m unittest -q tests.test_ci_local_rede_neutra`: 15 testes, OK.
- Três sondas da base (anda, é reescrita, não é informada), em repositório descartável com `gh` falso: OK.
- As duas specs do diff passaram na mutação do CI; suíte, instalação e catraca verdes. Pendente só o check que espera o parecer.
- Não verificado: a conferência local sobre um PR de verdade.

- ci: 3f50e04f856647c4de7fedc2676f2d933966bab6 verde
