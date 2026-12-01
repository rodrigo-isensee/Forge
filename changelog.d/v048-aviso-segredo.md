### Adicionado
- Hook `aviso_segredo` (BP10, item 21): no `UserPromptSubmit`, avisa o usuário (`systemMessage`, só aviso, nunca bloqueia) quando a mensagem traz um segredo colado, com o tipo da chave e sem o valor, que não vai nem ao erros.log (v048 E14.835).
