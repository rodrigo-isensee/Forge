---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-config-chave-e-valor
commit: 6c943d127ef18c331e2db422d9e010afddfff441
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, leitura do git config por lista positiva (E900.734, PR 1948)

## Parecer
**Aprovado.** Segunda passada: só o que mudou desde 7af1eb74ec918a8fda510919cd320b46eb8c875a, fora o que veio da develop. O hook lê os argumentos na ordem do git, e a opção que ele não conhece conta como gravação.

afrouxamento real: não. As formas recusadas que agora passam não gravam nada no git 2.53.0; nenhuma asserção, regra ou guarda saiu, e a opção fora da lista passa a ser recusada com chave protegida.

- ci: 6c943d127ef18c331e2db422d9e010afddfff441 verde

Run 52487046980: as 10 partes da suíte, a instalação e a mutação das 6 specs do diff verdes. Pendentes, só os que esperam o parecer ou o rótulo do dono.

### A lista positiva é uma regra só
Uma condição decide: a opção que não é ação de leitura, neutra nem de gravação conhecida é dúvida, e a dúvida conta como gravação. Não há ramo por opção. Dela saem três efeitos, cada um com mutante: a chave protegida é procurada na linha toda, o `--worktree` não libera a linha e a dica diz o motivo.

O `--` que abre a linha tem duas linhas à parte, que não pertencem à lista: uma segue a leitura do git; a outra mantém a recusa que já existia para o objeto de troca, também quando o comando só lê. Escolha conservadora, com mutante.

### As formas que agora passam
Comparadas a base, a passada anterior e o head em 535.170 combinações de até quatro palavras, 1.014 deixaram de ser recusadas (498 delas eram recusadas na base). As 1.014 rodaram no git 2.53.0, em repositório descartável com chaves protegidas já gravadas: nenhuma mudou a configuração local, a da worktree, a global ou a do sistema, nem criou arquivo. As gravações de controle mudaram o arquivo, como esperado.

### Os mutantes antigos
O de `tests/mutantes/v0435-hooks-n2.json` que cobre a gravação de objeto de troca segue provando a mesma guarda: só o texto procurado mudou, a troca continua esvaziando a busca e o teste é o mesmo. Os de `impl-furo-hook-a-a3.json` e `impl-furo-hook-a-a3-2.json` também acompanham o texto novo, com as mesmas guardas e testes. O do `--` repetido, em `v052-config-chave-e-valor.json`, aponta agora para um teste que só essa guarda decide. Todas essas specs estão verdes no CI deste head.

### O que foi conferido
- `tests/test_hooks_conformidade_formas.py` no head: 32 testes verdes aqui.
- O merge da develop não alterou o hook, os testes nem as specs do item.
- As leituras do dia a dia seguem aceitas, com teste; a opção abreviada, agrupada ou negada com chave protegida passa a ser recusada, e a dica diz o que fazer.
- Tamanho dentro do teto, um comportamento.

### Limite
A ordem dos argumentos foi conferida só no git 2.53.0, como diz a descrição do PR.
