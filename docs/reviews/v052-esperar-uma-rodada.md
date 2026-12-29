---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-uma-rodada
commit: 6455ec35d7eb05e2a7ec915b9bec296820b93599
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052-esperar-uma-rodada (PR 1946, E900.712)

- ci: 6455ec35d7eb05e2a7ec915b9bec296820b93599 verde

afrouxamento real: não. O diff só tem texto de skill, o teste dela e o fragmento do changelog. Nenhum hook, regra com ID, workflow ou item de `tests/config.json` muda, e o laço novo só lê a rodada.

## Achados
- A1 (recomendado) skills/esperar-estado/envio-longo.md:50 · No `fim=vermelho`, `gh run view <n> --log-failed` não serve a todos os casos da linha: rodada pulada real saiu vazia e rodada `startup_failure` real deu `log not found`. Sugestão: sem log, ler `gh run view <n>`.

## Sondas

## Parecer
Aprovado. O laço espera uma rodada até o fim, com prazo por chamada, e a linha `fim=` diz a verdade nas seis saídas. O A1 não muda o veredito do laço, só a leitura seguinte.

**Os cortes na `SKILL.md` não mudam regra.**
- "um laço sobre eles": a frase segue mandando esperar o PR, e não os checks. O motivo continua na seção "Por que o estado do PR, e não os checks" do `envio-longo.md`, e a regra 3 não mudou.
- "Integrado" e "Fechado": repetiam `MERGED` e `CLOSED`, que estão na mesma linha da tabela. As ações ficaram iguais.

**As saídas novas são coerentes com as outras formas.**
- O código 1 só no teto é a mesma convenção do laço do PR, e o texto manda decidir pela linha `fim=`.
- `success` é o único verde. Pulada e neutra dão vermelho, como o exigido pulado ou neutro no `forge-vigiar-ci`.
- Cinco voltas de 30 s cabem nos 170 s por chamada.
- A dica que o `gh` escreve no stderr não confunde o laço: sem o texto `rodada=`, o caso cai em erro, nunca em verde.

**O código 5 confere com o `bin/forge-fechar`.** Ele só sai depois do merge, quando o CI do push não ficou verde. O `aviso:` do passo 8 existe, e a limpeza pendente pode vir junto, inclusive com `--sem-limpar`.

## Provas
- CI do head revisado, lido com `gh pr checks 1946`: suíte (10 partes), teto de pulados, instalação, verificações longas, mutação e catraca em `pass`; pendente só `bateria (espera parecer)`.
- `python3 -m unittest tests.test_esperar_estado`: 45 testes, OK.
- O laço do texto contra rodadas reais: verde, vermelha, cancelada e inexistente deram a saída esperada. Numa rodada real em andamento, só a leitura do `gh` foi conferida, sem esperar o teto.
- Não rodado aqui: a suíte inteira e a mutação (só no CI). As saídas de erro e de teto valem pelo `gh` falso do teste.
