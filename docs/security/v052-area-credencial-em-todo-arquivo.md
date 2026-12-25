---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-area-credencial-em-todo-arquivo
commit: 595dc102b1d1555c825a661269e531a390c9e0e2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, E900.66 (PR 1739, 2.ª rodada)

Aprovado. O único achado da rodada anterior está resolvido, e o delta não muda o comportamento do código.

Gatilhos: segredos e configuração (busca de credencial antes de salvar a área).

- ci: 595dc102b1d1555c825a661269e531a390c9e0e2 verde

## Achados

## Sondas

## Achados anteriores
**A1: resolvido.** O teste novo usa um nome que o git põe entre aspas (`tests/test_area_git_neutro.py:161-163`), o caso em que a limpeza do nome em `bin/forge-check:7473` muda o aviso. O mutante que tira a limpeza inteira aponta agora para esse teste, e um mutante novo cobre a parte da tabulação (`tests/mutantes/v052-area-credencial-em-todo-arquivo-2.json:22-36`). O check de mutação dessa spec, vermelho na rodada anterior, terminou verde no head revisado.

## O que foi conferido
- **Delta lido:** `4248819eb..595dc102b`. No código, só o comentário de `bin/forge-check:7473` mudou; a instrução da linha é a mesma. O resto é o teste e a spec de mutação.
- **Credencial que era achada e passa a escapar:** nenhuma pelo delta, que não toca a busca. A comparação entre base e head da rodada anterior continua valendo.
- **Valor nunca exibido:** o teste novo passa pela mesma conferência dos outros, que exige a ausência do valor na saída e nada commitado nem enviado. O valor falso segue montado em partes, e o corpo do PR não traz texto com forma de credencial.
- **Falha do git na busca:** a recusa antes do commit e do envio não foi tocada pelo delta (`bin/forge-check:7464` e `bin/forge-check:7515-7519`).
- **Auxiliar de teste:** o parâmetro novo só troca o nome esperado no aviso; sem ele, a conferência dos testes anteriores é a mesma.

## Há afrouxamento real de controle?
**Afrouxamento real: não.** O delta não muda comportamento e acrescenta prova; o PR inteiro lê mais conteúdo e recusa em mais casos do que a base.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação e as duas specs de mutação terminaram verdes. Os 16 testes do arquivo tocado passam também aqui. A `catraca` espera o rótulo do dono.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e os testes do arquivo tocado. Suíte e mutação não rodaram aqui, só no CI.
