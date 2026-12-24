---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-arvore-conferida
commit: 960fe5eadd47aa4dc59a8a5f4089a70a33f01f7a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (E1.3929, PR 1723)

afrouxamento real: não. O delta só declara um mutante; o gancho e os testes são os mesmos do parecer anterior, e nenhum bloqueio de hoje saiu.

## Parecer
Aprovado. Revalidação; delta lido: `74ce0986a..960fe5ead`. Fora os pareceres, muda um arquivo só: `tests/mutantes/v049-prepush-arvore-conferida-2.json`, com um mutante a mais, para o achado A1 do QA.

**O mutante é da guarda certa?** Sim. Ele troca a linha `.githooks/pre-push:289`, a que responde "não limpa" quando há mudança, por uma que aceita sempre. O trecho aparece uma vez só no gancho. `forge-mutante --cobertura` lista a linha 289 como coberta e não aponta linha sem mutante; `--conferir` acha todos os trechos no lugar.

**O teste o mata pelo motivo certo?** Sim. Pela leitura, com a guarda trocada a função aceita a árvore com arquivo mudado, e `test_arquivo_mudado_preparado_ou_novo_nao_e_limpa` cai na primeira asserção ("mudado"), não por erro de montagem. A prova da morte é o job de mutação dessa spec no CI do head, com sucesso.

## Perguntas do brief
- **O diff do gancho é igual ao trecho que o dono aplicou?** Sim, segue valendo do parecer anterior: o gancho não mudou desde `74ce0986a`, o commit do dono.
- **Algum bloqueio de hoje saiu?** Não, segue valendo: os quatro usos da conferência (linhas 438, 457, 575 e 726) e a queda na suíte inteira (linha 301) estão no lugar.

**Conferido aqui:** os 7 casos da classe `Funcoes` de `tests.test_pre_push_arvore_conferida`, onde está o teste citado, verdes. Suíte e mutação das duas specs, pelo CI do head.

- ci: 960fe5eadd47aa4dc59a8a5f4089a70a33f01f7a verde
