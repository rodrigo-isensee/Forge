---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: 3e71d7433b9651f39dc5171bb6771763424d7439
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, o hook de parecer lê o remoto pelo git comum (PR 1986)

## Achados
- A1 (recomendado) hooks/parecer.py:1066 · a conferência do origin e a leitura do remoto não consideram as mesmas fontes de config do git; reproduzido em repositório de brinquedo. Sugestão: usar as mesmas fontes nas duas.

## Parecer
Aprovado.

- Chamadas do git: as do hook passam pelo `git()` do `bin/forge-check`. O `rodar_na_promocao` ficou só com o `gh` e o script da promoção. O teste que percorre `hooks/` recusa a rede do git fora da função comum e afirma o mínimo de arquivos lidos.
- Falha: na leitura do origin e na do remoto, código diferente de 0, prazo vencido e erro do sistema recusam com o código 2. Cada ramo tem teste de comportamento e mutante declarado.
- Teste antigo mudado: o `ssh` falso saiu da config da cópia para a do usuário do teste, que é a que a leitura usa agora. As asserções são as mesmas, e o caso da leitura que falha segue recusado.
- Mutante reapontado: a guarda é a mesma, a que tira as variáveis do git herdadas em `rodar_na_promocao`. O teste antigo deixou de alcançá-la, porque a leitura do remoto saiu dessa função; o novo a exercita direto. As duas specs do diff passaram no CI.
- A1 não bloqueia: a diferença está só no que o próprio usuário define na sessão, com a mesma confiança da config global dele, que já valia antes, e é o contrato escrito do `git()` comum.
- Script da promoção: não muda neste PR; a parte dele é da etapa E900.955 e não reprova esta entrega.
- Tamanho: 22 linhas de código novas, um comportamento só. O critério de reversão está no PR.

- afrouxamento real: não

Motivo: na leitura do remoto, a rede e a credencial passam a ser as do usuário, e não as da cópia; o prazo do git cai de 8 s para 5 s e a falha recusa, como antes. A única fonte a mais (A1) é do próprio usuário.

Rodado aqui: `python3 -m unittest -v tests.test_hook_parecer_git_limpo`, 7 testes, OK. A suíte e a mutação são as do CI.

- ci: 3e71d7433b9651f39dc5171bb6771763424d7439 verde
