---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-repo-no-parecer-delta
commit: 4b6c68d5ab4fda05f2271be5ca4849190e086d16
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (resolver_repo, F-2 parte 1, PR 1437)

Etapa E1.1866, brief v049-security-engineer-405, head revisado 4b6c68d5, base 4c23d947. Primeira rodada. Depois do head, só o commit do parecer de review (5bf15f54, só `docs/reviews/`); o código de `bin/` e `tests/` é idêntico ao do head.

- ci: 4b6c68d5ab4fda05f2271be5ca4849190e086d16 verde

Contagem por severidade: crítica 0, alta 0, média 1, baixa 0, informativa 3. Veredito: reprovado (1 bloqueante).

## Gatilhos
Gatilhos: controle que analisa entrada (leitura de linha declarativa do pedido que decide o repositório medido), execução de subprocesso com caminho vindo de entrada.

## Ataques do brief
Sondas rodadas em repositórios descartáveis na área temporária da sessão, com o módulo do head (`bin/forge_repo_codigo.py`).

1. **Linha forjada fora do começo do texto:** no meio da linha (`texto Repositório de código: <repo> fim`) não vale (`não medido`, rc 0); em citação (`> ...`) não vale. **Vale** dentro de bloco de código cercado e com 4 espaços de recuo (bloco de código indentado): devolve o repositório, rc 0 (S1, S2). Ataque bem-sucedido: achado A1.
2. **`--repo` malicioso:** caminho relativo e `..` são resolvidos contra o diretório atual (`bin/forge_repo_codigo.py:66`), por desenho: é entrada do operador, não de terceiro. Valor começando por `-` não vira opção: `--repo=-c...` vira caminho absoluto (`<cwd>/-c...`, o `-C` recebe o caminho inteiro), rc 3; `--repo -x` separado é recusado pelo leitor de argumentos (rc 2). URL com usuário e senha vira caminho local inexistente, rc 3; nunca chega a operação de rede. Ataque sem sucesso (ver informativas I1).
3. **Repositório bare, ausente, sem permissão, a pasta `.git`:** todos rc 3 com o motivo do git (`must be run in a work tree`, `cannot change to`, `not a git repository`); pedido ausente rc 2. Nenhuma medida falsa. As `GIT_*` herdadas são removidas antes do subprocesso (`bin/forge_repo_codigo.py:51`). Ataque sem sucesso.

## Achados
- A1 (bloqueante) bin/forge_repo_codigo.py:20 · a linha 'Repositório de código:' vale dentro de bloco de código cercado e com 4 espaços de recuo (S1, S2): exemplo citado no pedido redireciona a medida para outro repositório com rc 0; o brief exige que não valha

## Sondas
- S1 · pedido com as linhas "```", "Repositório de código: <repo git descartável>", "```" e nada mais; forge_repo_codigo.py <pedido> · espera: não medido, rc 0 · obtido: a raiz do repositório citado, rc 0
- S2 · pedido com a única linha "    Repositório de código: <repo git descartável>" (4 espaços de recuo); forge_repo_codigo.py <pedido> · espera: não medido, rc 0 · obtido: a raiz do repositório citado, rc 0

## Detalhe dos achados
**A1 (média, bloqueante).** Evidência: `bin/forge_repo_codigo.py:20` (o padrão aceita `^\s*` sem limite) e `:37` (o laço lê todas as linhas, sem saber de cerca de código). Caminho de ataque: o pedido acumula texto citado (histórico, briefs e relatórios colados); um exemplo da declaração dentro de cerca de código, num pedido do próprio Forge que não tem linha real, passa a ser a declaração, e na parte 2 o `forge-check parecer delta` e o `entrega` medem o diff no repositório errado com rc 0, o que pode esconder um delta de código da revalidação. Com uma linha real presente, a divergência dá rc 2 (falha fechada), então o risco é o pedido sem linha real. Hoje não há chamador (parte 1), por isso média e não alta; o requisito do ataque 1 do brief é explícito. Correção mínima: ignorar as linhas entre cercas (linha que começa, com até 3 espaços, por três crases ou três tis, até a cerca de fechamento) e limitar o recuo a até 3 espaços (recuo de 4 ou tabulação é bloco de código), e dois testes com as entradas de S1 e S2 esperando `não medido`. Esforço P. Dono: tech-lead (autor da E1.1727). Dimensão nova da matriz do analisador: contexto markdown da linha (cerca, recuo, citação, item de lista).

**Informativas (sem caminho de ataque realista, não bloqueiam):**
- I1: a mensagem de recusa ecoa o `--repo` inteiro no stderr (`bin/forge_repo_codigo.py:59`); um operador que cole URL com credencial a vê no próprio terminal e no que for capturado. Não explorável: a entrada é do próprio operador.
- I2: `--repo ''` é tratado como ausente (`bin/forge_repo_codigo.py:65`) e cai na linha do pedido, que é a declarada; não produz medida falsa. Na parte 2, a chamada deve passar o `--repo` só quando houver valor.
- I3: uma pasta comum dentro de um repositório resolve para a raiz do repositório que a contém (o docstring diz "pasta comum" dá rc 3); é o caminho declarado, não suposição. Vale registrar no docstring para a parte 2.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: sondas locais com repositórios descartáveis e leitura do diff; gitleaks não foi necessário (o diff não traz credencial). A prova da suíte é o CI do head (DECISÃO DO DONO 13/12 15:56), sem suíte local.
