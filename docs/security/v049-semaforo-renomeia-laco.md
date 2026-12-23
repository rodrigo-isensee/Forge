---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-renomeia-laco
commit: b83e141e995010dd862c50dde2b17d702667fb04
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049-semaforo-renomeia-laco

PR 1655 (E1.3313, cartão SEMAFORO-UNICO-PARA-QUALQUER-SUITE, PR-3), diff `fcc789a27..b83e141e9`.

## Gatilhos
Gatilhos: hook de controle da fábrica (`hooks/pesado.py`, semáforo de carga e memória), spec de mutante da guarda dele.

## Veredito: sem afrouxamento real
`hooks/pesado.py` do head é idêntico, byte a byte, ao da base com `esperar_a_vez` trocado por `esperar_na_fila` (2 ocorrências: a chamada na linha 497 e a definição na 518). O nome novo não existia na base, então não encobre outra função. Prazo, recusa `R-TETO`, `SAIDA_SEM_VEZ`, checagem do dono da sessão e soltura da senha não mudam.

Os três ataques da E1.3313:
- Chamador de fora com o nome antigo: não há. Os usos do módulo `pesado` em `bin/`, `hooks/`, `scripts/`, `stacks/`, `templates/` e `tests/` foram extraídos pela árvore sintática e nenhum pede o nome antigo. Importam o módulo, fora dos testes: `bin/forge-pesado:29`, `bin/forge-status:137`, `bin/forge-mutante:1897`, `hooks/_maquina.py:103` e `hooks/agentes.py:92`.
- Alias sobrevivente: não há. O nome antigo tem zero ocorrências em `hooks/`, e `hooks/pesado.py` não usa acesso dinâmico a nome. A única definição que resta em `bin/` e `hooks/` é a do cliente, `bin/forge_semaforo.py:27`.
- Programa que leia o hook por nome de função: não há. O cliente (`bin/forge_semaforo.py:34`), o `.githooks/pre-push:659` e o `hooks/hooks.json` executam o arquivo pelo caminho. As buscas de definição por texto em `scripts/jarvis` e `scripts/jarvis-forge` miram outras funções. Cliente e hook de versões diferentes também não dependem do nome.

Specs de mutante antigas: nenhum trecho `de` que mira `hooks/pesado.py` muda de contagem entre a base e o head, então nenhuma guarda perdeu cobertura. Nos testes só muda o nome chamado, sem asserção alterada.

Provas: CI do head, run 51049529064, com suíte 10/10, mutação da spec do diff, instalação e catraca verdes; só `bateria` espera os pareceres. Local: `test_pesado_fila`, `test_hooks_pesado`, `test_pesado_v046`, `test_esperar_a_vez_unica` e `test_forge_semaforo`, 55 testes, OK (1 pulado).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Informativa, sem caminho de ataque: nenhum teste barra um alias futuro do nome antigo em `hooks/` (`tests/test_esperar_a_vez_unica.py:92` só olha `bin/`). Um alias apontaria para o mesmo laço, com as mesmas guardas; é clareza, não controle. A lacuna já está no registro do pedido (SEMAFORO-ALIAS-SEM-TESTE) e não pede correção neste PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática, comparação das duas versões e execução local dos testes citados. Varredores de segredo, SAST e linters de workflow não foram rodados localmente; o diff não traz workflow nem dependência.
