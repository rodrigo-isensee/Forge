---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-brief-sem-pr-para-quem-nao-abre
commit: 0ffc960ef37b2b73047636bd8c5f5442593af14f
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, E900.1913 (PR 2114)

Aprovado, sem achados. A mudança troca duas frases do brief de quem o hook não deixa abrir PR. Nenhuma prova sai, e a permissão de abrir PR segue decidida só pelo hook.

Gatilhos: caminho protegido da catraca (`bin/forge-check`).

- ci: 0ffc960ef37b2b73047636bd8c5f5442593af14f verde

## Achados

## Sondas

## Respostas às perguntas
1. **Alguma prova exigida do autor, da entrega ou do merge sai do brief de algum papel?** Não. O brief da base e o do head foram comparados em 1248 combinações: os 12 agentes do plugin e o brief sem destino, 8 valores de etapa, dentro e fora do Forge, com e sem PR, com e sem branch. Em 1098 o resultado é idêntico. Nas outras 150 a diferença é só a das duas frases, sempre em papel que não é o tech-lead. A descrição do PR pela catraca, a entrega pelo CI e o CI no head continuam pedidos (`bin/forge-check:12350`, `bin/forge-check:12726`).
2. **O nome do papel ou a política lida põem texto de fora no brief?** Não por esta mudança. `frases_do_pr` só devolve um de dois pares constantes (`bin/forge-check:12277-12278`, `bin/forge-check:12319-12325`); o destino e a política entram apenas na comparação. Destino com espaço, maiúscula, quebra de linha ou texto a mais recebe a frase de quem não abre. Política com texto estranho no nome do papel ou na lista também só escolhe entre os dois pares.
3. **E com a política ausente ou malformada?** Ilegível, vazia ou com a raiz de outro tipo: ninguém recebe a ordem de abrir. Com `acoes`, `papeis` ou `pr_criar` de tipo errado, a função termina em erro e nenhum brief sai. Com outra parte inválida, o tech-lead ainda recebe a ordem, mas o hook valida a política inteira e recusa a todos. Nenhum caso concede permissão, e o arquivo da política é protegido: não há caminho de ataque.

## Há afrouxamento real de controle?
**afrouxamento real: não.** O hook e a política dele não mudam, nenhuma recusa ou prova sai, e a ordem de abrir PR passa a ir a menos papéis. A troca em `test_brief_de_codigo_manda_abrir_no_primeiro_commit_uma_vez` mantém a contagem 1 da ordem de abrir e passa a contar também as outras três frases; o destino do teste passou a ser o tech-lead, e os demais papéis ganharam teste próprio.

## Provas
- Comparação da base `667c9605e75cc226b213182509f6858be7d12703` com o head, com pedido de mentira e as consultas ao repositório e ao PR simuladas; nenhum comando do brief foi executado.
- `tests.test_brief_rascunho_primeiro_commit`: 8 testes, `OK`, na cópia de revisão.
- Mutação da spec do diff, lida no registro do CI do PR: SP-M1 a SP-M5 morreram.
- Suíte: verde no CI do commit revisado. Faltam só os status que esperam o parecer e o rótulo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a comparação acima e o teste do item. Suíte e mutação só no CI.
