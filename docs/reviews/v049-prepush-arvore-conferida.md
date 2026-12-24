---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-arvore-conferida
commit: 74ce0986ab4d1888bdd93ce0da27e135f0d97e07
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (E1.3908, PR 1723)

afrouxamento real: não. O delta só acrescenta recusa: entrada marcada do índice deixa de contar como árvore limpa. Nenhum bloqueio de hoje saiu do gancho.

## Parecer
Aprovado. Revalidação da volta; delta lido: `415bcebfa..74ce0986a` (`.githooks/pre-push`, o teste, as duas specs de mutação e o fragmento).

**Achados da rodada anterior**
- A1 (bloqueante): fechado. `.githooks/pre-push:282-283` lê a marca de cada entrada e só aceita a comum. As sondas S1 e S2 viraram teste do gancho inteiro (`test_arquivo_marcado_e_mudado_nao_vira_prova`), que também confere que a prova volta a ser gravada sem a marca.
- A2 (recomendado): fechado. `.githooks/pre-push:303` leva a mesma opção das outras leituras do trecho, com teste do gancho inteiro nos três modos (`test_gancho_inteiro_nao_segue_o_monitor_da_config`).

**O diff do gancho é igual ao trecho que o dono aplicou?** Sim. O dono aplicou e enviou o gancho, com autorização; por isso ele não consta do brief do autor. As linhas do diff entre `415bcebfa` e `74ce0986a` são idênticas às do trecho entregue (`trecho-0507-prepush-volta.patch`), e o commit `74ce0986a` só toca esse arquivo.

**Algum bloqueio saiu?** Não. Os quatro usos da conferência (linhas 438, 457, 575 e 726) seguem no lugar, e o índice que não é simples ainda leva à suíte inteira (linha 301).

**Specs:** as guardas do índice ilegível e do modo 160000 citam o texto novo, e cada guarda nova tem o seu mutante.

**Fragmento:** concordo com o recomendado da segurança sobre a frase do `changelog.d/`; é precisão de texto e não segura o merge.

**Conferido aqui:** os 14 casos de `tests.test_pre_push_arvore_conferida` verdes; `shellcheck` do gancho sem aviso. Suíte e mutação das duas specs, pelo CI do head.

- ci: 74ce0986ab4d1888bdd93ce0da27e135f0d97e07 verde
