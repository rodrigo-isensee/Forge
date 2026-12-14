---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-sem-reinicio-com-portoes
commit: 417bf0c016e9cbb1fc542a82ecda46668292a7fc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (PR 1448, sem reinício com portões no ar, E1.1915)

1ª rodada, head 417bf0c0 (`gh pr view 1448` deu o mesmo head; nada depois dele). Li o diff inteiro contra a develop: `agents/jarvis.md` (description, passo 5 e passo 8), `tests/test_jarvis_sem_reinicio.py` (novo) e o fragmento do changelog. CI do head (run 49165958712, `headSha` 417bf0c0, `success`): suíte 1 a 10, instalação, bateria e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: 417bf0c016e9cbb1fc542a82ecda46668292a7fc verde

Contagem por severidade: crítica 0, alta 0, média 0, baixa 0, informativa 1. Veredito: aprovado.

## Gatilhos
Gatilhos: texto de regra do núcleo do Jarvis (portões `R-REVIEW` e `R-SEGURANCA`), frontmatter de agente

## Achados

## Sondas

## Detalhe dos achados
**Ataque 1 (a frase nova abre exceção para reiniciar sem avisar?): não abre.** `agents/jarvis.md:31` tem uma condicional só, `se inevitável`, e ela impõe as duas obrigações juntas (avisar o dono antes e esperar os pareceres publicados); não há `salvo`, `exceto`, `a menos que` nem `sem avisar`. O teste novo fixa isso: `tests/test_jarvis_sem_reinicio.py:42-46` conta uma única ocorrência de `inevitável` e reprova esses conectores no passo 5; `:28-31` prende a frase ao trecho dos portões. Sem efeito na barreira: mesmo que a regra fosse ignorada, o merge segue preso ao parecer pelo CI (`bateria (espera parecer)`) e pelo `forge-check`; o reinício perde trabalho em curso, não contorna portão. Por isso o texto é regra de processo, sem caminho de ataque.

**Ataque 2 (a compactação tira regra com ID, invariante ou trecho exigido?): não tira.** IDs nas linhas removidas e nas adicionadas de `agents/jarvis.md` são o mesmo conjunto: `R-FLUXO`, `R-PROVA`, `R-REVIEW`, `R-SEGURANCA`, `R-VERIFY`. Passo 8 (`:34`): seguem os cinco trechos de `tests/test_jarvis_nucleo.py:98-99` (`forge-check vazio --ref <branch>`, `só vazio: sim encerra`, `não verificável não encerra`, `linha inteira`, `a branch e a worktree ficam até a limpeza normal (R-VERIFY)`) e nenhum dos proibidos (`branch -D`, `worktree remove`, `push --delete`); a frase cortada era redundante com o `só vazio: sim encerra` que ficou. Description (`:3`): nenhuma das 56 entradas de `invariantes` para `agents/jarvis.md` em `tests/config.json` está no frontmatter; o que saiu dela (custo e risco com recomendação, fala só no marco) segue no corpo em `:14` (`R-DECISAO`, `com a recomendação`) e `:15` (`Falar só no marco`, invariante). `python3 -m unittest tests.test_jarvis_sem_reinicio tests.test_jarvis_nucleo`: 51 testes OK; a suíte inteira é a do CI acima.

**Ataque 3 (retomada coerente com a regra?): coerente.** No passo 5 a regra vem antes da retomada (`:31`; o teste `:33-38` confere a ordem): com a instância viva, `SendMessage` com o id só com `revalida: sim`; depois de reinício inevitável (avisado), `sem a instância (sessão reiniciada), abra uma nova com o mesmo brief`, igual a `skills/briefs-e-conferencia/autor-ate-o-merge.md:9` (agente novo quando a sessão reiniciou e o id se perdeu). A regra nova não remove nenhum dos dois caminhos.

**Informativa (sem cartão):** a queda não escolhida da sessão (processo morto, máquina reiniciada) não permite aviso prévio; a regra não a cobre nem precisa, porque a retomada por instância nova cobre o depois e o portão segue no CI. Fica como leitura, não como recomendação.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `gh pr view`/`gh pr checks`/`gh run view` (só leitura), grep nos testes e em `tests/config.json`, os dois testes do delta. O delta não traz segredo, dependência nem workflow; varredura de segredo e de dependências não se aplica.
