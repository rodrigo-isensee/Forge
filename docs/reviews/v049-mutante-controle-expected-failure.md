---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-controle-expected-failure
commit: 0de209bd8c4313a15e9570b2a25f949c07cfc952
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4179, PR 1894)

## Achados
- A1 (recomendado) bin/forge-mutante:1648 · O aviso diz a causa e o teste, mas não o próximo passo; a linha vizinha do controle vermelho diz ("commite o teste e rode de novo"). Sugestão: acrescentar "declare um teste que passe sem o mutante".

## Sondas

## Parecer
Aprovado. O teste declarado que só dá a falha esperada sai agora como `sem veredito`, com a causa e o nome do teste, saída 2 e sem rodar o mutante. O escopo é o pedido: um comportamento, 26 linhas tocadas em `bin/forge-mutante`.

- ci: 0de209bd8c4313a15e9570b2a25f949c07cfc952 verde

No job de mutação do CI, os nove mutantes declarados em `tests/mutantes/v049-mutante-expected.json` morreram. Aqui rodei só os dois testes novos (`Ran 2 tests`, `OK`).

### Base contra head
Rodei os mesmos doze casos num repositório de brinquedo, com a ferramenta da base (7b55ce442df0) e com a do head:

| Teste declarado | Base | Head |
|---|---|---|
| sucesso inesperado, falha ou erro, cada um sozinho | controle vermelho, 2 | igual |
| teste inexistente | controle vermelho, com o aviso de teste fora do commit, 2 | igual |
| marcado junto de falha, erro, inexistente ou sucesso inesperado | controle vermelho, 2 | igual |
| só o marcado | controle vermelho, 2 | sem veredito com o aviso novo, 2 |
| classe com um marcado e um que passa; o mutante só muda o marcado | morreu, 0 | igual |
| classe com um marcado e um que passa; o que passa mata | morreu, 0 | igual |
| classe só com um pulado e um marcado; o mutante faz o marcado passar | morreu, 0 | sem veredito com o aviso novo, 2 |

### O caso declarado sem teste
Classe declarada com um teste marcado e outro que passa: se o mutante faz o marcado passar, a linha sai `morreu` mesmo sem o outro teste o matar. Reproduzi, e a base faz o mesmo. Não bloqueia: o PR não cria nem piora o caso, o corpo o declara, e a mudança de resultado do teste marcado também reprova a suíte do `unittest`. A parte que o PR decide, que é manter o veredito dessa classe no controle, tem asserção em `test_marcado_so_quando_o_declarado_nao_tem_outro_resultado` e mutante próprio.

### Afrouxamento
afrouxamento real: não. Nenhum caso que saía 2 passou a sair 0 ou 1, e a função `veredito` não mudou. Um caso ficou mais estrito: a classe só com pulado e marcado, que contava como morte, agora sai 2. Nenhum teste existente mudou.

### Boas práticas
Lidas as regras de leitura que alcançam o diff: nomes, tamanho das funções e regras com ID estão em ordem. O texto de ajuda do script e o fragmento em `changelog.d/` acompanham a mudança. O `scripts/placar-mutacao.py` e o `scripts/anotar-motivo.py` já reconhecem a classe `sem veredito`. A segurança fica com o parecer próprio.
