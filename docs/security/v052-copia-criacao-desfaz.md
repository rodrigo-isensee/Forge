---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: f92448a1b3702a8e2f3b6e230c7290e0af70d17c
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1137 (PR 2010)

Reprovado por um defeito provado: com duas worktrees pedidas no mesmo destino, a segunda, recusada ou parada, pode apagar o registro da primeira. O apagar da pasta e o envio do sinal estão corretos.

Gatilhos: nenhum da lista; o bloqueante é defeito de comportamento provado (`R-SEGURANCA`, `R-REVIEW`).

- ci: f92448a1b3702a8e2f3b6e230c7290e0af70d17c verde

## Achados
- A1 (bloqueante) bin/forge-copia:415 · reproduzido: sem a pasta travada por esta chamada, o desfazer ainda apaga todo registro de worktree novo que aponta para o destino, também o de outra criação. A primeira worktree deixa de ser um repositório. Na develop, a mesma sonda não a afeta.
- A2 (recomendado) bin/forge-copia:385 · reproduzido: com a entrada padrão fechada, a pasta abre no descritor 0, que o código lê como "sem pasta" (também em 413). A criação sai com 2, culpa outro processo e deixa a pasta vazia. Na develop, a mesma chamada cria a cópia.

## Sondas

## Detalhe dos achados
**A1, severidade média, esforço P, dono: autor do `bin/forge-copia`.**
- Sequência: a segunda chamada tira a `foto` dos registros; a primeira cria a worktree no mesmo destino; a segunda encontra a pasta ocupada e recusa. O registro da primeira não está na `foto` e aponta para o destino, então `registros()` o devolve e a linha 415 o apaga. O mesmo ocorre se a segunda recebe um sinal nesse intervalo.
- Efeito: os arquivos e a branch da primeira ficam, mas o git deixa de reconhecer a pasta dela, e o que só estava no índice se perde. A mensagem diz apenas que a branch da segunda foi apagada.
- Alcance: só entre processos do mesmo usuário, sem fronteira de privilégio. A sonda alargou o intervalo com um git de teste; a frequência sem isso não foi medida.
- Correção mínima: na linha 415, só percorrer `registros()` quando `self.fd is not None`. Sem a pasta travada, nenhum registro é provadamente desta chamada. Pede um teste para a recusa e outro para o sinal.

**A2, severidade baixa, esforço P, mesmo dono.** Falha fechada, sem perda de dado. Correção mínima: comparar com `None` nas linhas 385 e 413.

As duas correções foram aplicadas numa cópia descartável: as sondas de A1 e A2 passaram, e os 27 testes de `tests/test_copia_criacao_desfaz.py` seguiram verdes.

## Respostas às perguntas
1. **Apagar por caminho.** Link simbólico dentro da cópia sai sem levar o alvo, porque o conteúdo é apagado pelo descritor aberto sem seguir link (`bin/forge-copia:382`). Pasta trocada no meio, por outra pasta ou por um link para fora da área, é recusada por dispositivo e inode, e nada se apaga. Pelo nome só sai pasta vazia. O destino segue conferido contra a área das cópias antes da criação (`bin/forge-copia:329-333`). A falha está no registro da worktree (A1), não na pasta.
2. **Sinal só ao processo que a chamada abriu.** Sim. O número vem do próprio filho, por um canal que só ele herda (`bin/forge-copia:354-365`). Sem terminal, o sinal vai ao grupo criado para ele. Com terminal, esse grupo não existe, o envio não acha alvo e só o filho direto é encerrado. Um processo vizinho seguiu vivo na sonda.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma recusa saiu, e há uma nova, a do destino ocupado. As specs de mutação anteriores só acompanham o texto novo das linhas, com as mesmas guardas, e a lista de ids legados encolheu. O A1 é defeito do desfazer, não controle enfraquecido.

## Provas
- `tests.test_copia_criacao_desfaz` na cópia de revisão: 27 testes, `OK`.
- A1, recusa: segunda chamada com código 1, nenhum registro restante, e `git status` na primeira worktree com código 128. Na develop: registro presente e código 0.
- A1, sinal: mesma perda, com a mensagem "apaguei o que ela criou".
- A2: código 2 no commit revisado e 0 na develop.
- Suíte e mutação: verdes no CI do commit revisado; só segue pendente o status que espera os pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas em pasta temporária com repositórios fictícios e o teste do diff. Suíte e mutação só no CI.
