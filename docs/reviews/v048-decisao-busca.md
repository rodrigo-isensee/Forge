---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-decisao-busca
commit: f25e5ff7109fb94c911cd7427bb273c6e06a3514
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.994, PR 1092, 1ª rodada)

Escopo: diff e5a9d87f..f25e5ff7 contra a develop (`bin/forge-check` `cmd_anotar`, `bin/forge_dono.py` `_falas` e `busca_antes_de_perguntar`, `tests/test_forge_dono.py` `BuscaAntesDePerguntar`, três specs de mutantes, o PA-M2 do v047 reescrito, fragmento de changelog), lido contra o desenho `docs/arquitetura/decisao-busca-antes-de-perguntar.md` (E14.836).

- ci: f25e5ff7109fb94c911cd7427bb273c6e06a3514 verde

CI: run 46596163117 (`gh run view`, headSha f25e5ff7 conferido, `success`), com suíte 1/5 a 5/5, instalação, teto de pulados, bateria (passos, verificações longas, python 3.14) e árvore provada em `success`. O head da branch está em 74f40883, que só soma os pareceres de QA e de segurança (diff em `docs/qa/` e `docs/security/`).

## Os três pontos do pedido

**1. O bloqueio não pega pergunta legítima.**
- Retroteste nas perguntas reais: as 84 linhas `PERGUNTA AO DONO` de `~/.forge-contrib/docs/pedidos/*.md`, cada uma contra o texto do pedido anterior a ela e com os cartões do KANBAN.md, passaram por `decisao_que_responde`. Resultado: 1 bloqueio, em `v048.md:1952` (21:40, `tipo=risco`, #1032). A decisão de 21:29 já tinha respondido "A, para os dois", e o #1032 estava mesclado às 21:31. É exatamente o caso que o cartão pede para barrar: nenhum falso positivo nos dados reais.
- O bloqueio exige o tipo, a ref exata, a decisão com hora e a falta da citação. A recusa diz como revisar a decisão (citar "decisão de HH:MM"), o que cumpre a ordem de 30/11 08:13.
- A implementação bloqueia menos que o desenho: a vigente é por ref, e não pelo par (ref, tipo), e não há tipo pelo `peso`. Fica no lado seguro (A2).
- Falso positivo possível, provado por sonda: o dono responde só parte de uma pergunta com duas questões, e a 2ª questão, repetida, é recusada (A1). O desenho aceita esse risco (§8), há saída pela citação, e o `decisoes --abertas` já trata essa pergunta como fechada. Por isso o achado é recomendado.

**2. A mudança em `bin/forge-check` só aperta.**
- A busca roda só com `tipo == "pergunta" and not recusa` e só atribui a `recusa` quando ela é falsa. Não há como apagar uma recusa de `recusa_da_pergunta` (D5) ou de `recusa_de_corte` (E6).
- Sonda: tirei o `and not recusa` de `bin/forge-check:6081` e rodei `tests.test_forge_dono` e `tests.test_anotar`: 37 falhas (por exemplo, `TravaDeOrigem.test_origem_nao_achada_pede_dois_lugares` grava a pergunta que devia recusar). A suíte atual mata a troca que afrouxaria.
- Os avisos entram na saída depois da linha `anotado:` e só para a pergunta, que não tem `saida` de propagação. A ordem das linhas da decisão não muda.
- Exceção não tratada na busca derruba o `anotar` com rc diferente de 0 e nada gravado. A falha é fechada, nunca abre.
- As 3 linhas ficaram fora do brief do autor, mas o desenho as previa (§5, "2 linhas em `cmd_anotar`").

**3. Os 23 mutantes declarados.**
- `bin/forge-mutante --processos 1` nas três specs `v048-decisao-busca*.json`, rev f25e5ff7: M1 a M23 morreram.
- `PA-M2` (v047, reescrito para o novo `elif`) também morreu.
- `bin/forge-mutante --cobertura --base e5a9d87f` deu rc 0: toda guarda mudada está coberta, e há duas isenções com motivo (`bin/forge_dono.py:691`, texto do aviso; `:728`, `or ""` que, sem ele, dá erro em toda a classe).
- Os M1 a M8 do desenho estão todos lá, e os M9 a M23 ampliam a cobertura (link simbólico, outro pedido, pergunta aberta, citação de outro dia, `_falas`).

## Testes afetados
`tests.test_forge_dono` e `tests.test_anotar` (129 testes) estão verdes no head numa worktree em `$TMPDIR`. No clone dentro de `~/.forge-contrib/wt/`, 6 testes de `SelarConfere` e de `ModeloDeProjeto` falham no head, e as mesmas classes passam no head e na base fora do contrib. A falha é do ambiente (caminho do agente da stack), não do diff.

## Regras de leitura
- Tamanho (H1): cerca de 125 linhas de código, abaixo do teto.
- Um comportamento só.
- Só a biblioteca padrão e nenhuma rede (`R-CUSTO`).
- Nada específico de projeto (`R-NEUTRO`).
- Commit único no padrão Conventional Commits, com o fragmento de changelog presente.

## Achados
- A1 (recomendado) bin/forge_dono.py:686 · a decisão herda todas as refs da pergunta que fecha: com "1a" respondendo só a 1ª de duas questões, `#1050: a questão 2 ficou sem resposta` (tipo=custo) é recusada como "já responde"; sugestão: refs só da decisão quando ela tem ref própria.
- A2 (recomendado) bin/forge_dono.py:705 · a vigente é a última decisão da ref (não do par ref+tipo, §3 do desenho) e o tipo não cai no `peso`: bloqueia menos que o desenho, no lado seguro; registrar o desvio no desenho ou no changelog.

## Sondas

## Parecer
Aprovado. O bloqueio é estreito e foi provado nos dados reais, com 1 recusa em 84 perguntas, e era verdadeira. A mudança em `cmd_anotar` só aperta, e a suíte mata a troca que afrouxaria. Os 23 mutantes declarados morreram, e a cobertura das guardas está completa. A1 e A2 são recomendados e viram cartão depois do merge.
