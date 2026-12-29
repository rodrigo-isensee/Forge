---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-uma-rodada
commit: 6455ec35d7eb05e2a7ec915b9bec296820b93599
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052-esperar-uma-rodada (PR 1946, E900.713)

Gatilhos: nenhum (texto de skill e teste; nenhum hook, regra com ID, workflow ou configuração muda)

- ci: 6455ec35d7eb05e2a7ec915b9bec296820b93599 verde

afrouxamento real: não. O diff só acrescenta uma forma pronta de leitura e a explicação do código 5; nenhum hook, regra, teste existente ou teto foi afrouxado, e o laço do PR não mudou.

## Achados

## Sondas

## Respostas do brief
- **O laço só lê?** Sim. O único comando do GitHub nele é `gh run view` (`skills/esperar-estado/envio-longo.md:42`). A seção não manda repetir a rodada nem juntar: a cancelada manda achar a substituta, e a inexistente e a de erro mandam conferir ou relatar.
- **Pulada, neutra ou ilegível sai como verde?** Não. `fim=verde` pede leitura com código 0 e o resultado `success` exato. Pulada, neutra e resultado nulo saem `vermelho`; resposta vazia, ilegível ou com código de erro sai `erro`, mesmo quando traz o texto de sucesso.
- **Há prazo?** Sim: 5 voltas de 30 s por chamada, com `fim=teto` e código 1, e até 20 chamadas na tabela.
- **O código 5 está descrito como no script?** Sim, confere com `bin/forge-fechar:3280` e `bin/forge-fechar:3286`.

## Provas e ferramentas
- CI do head: a rodada principal terminou em `success` neste commit; suíte (10 partes), mutação, instalação e catraca verdes; só `bateria` espera o parecer.
- Rodado aqui: `tests.test_esperar_estado` (45 testes, OK) e uma sonda local do laço, sem rede, com 12 respostas simuladas: todas na saída esperada.
- O texto do erro 404 foi conferido numa leitura real de rodada inexistente.
- Riscos aceitos: nenhum. Ferramenta que faltou: nenhuma.
