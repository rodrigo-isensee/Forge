---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-conformidade
commit: 82868c68f774bd8dca26f59ee0c55a1d682dd0d1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 · PR 1011, HOOK-PROPRIA-COPIA (E14.353, 1ª rodada)

Base `31ddb406955a61308387028d16428a9efb4d2e76`, head `82868c68f774bd8dca26f59ee0c55a1d682dd0d1` (4 commits: dcee7d98, 01067d30, eca283b9, 82868c68).

## Ferramentas (citadas, sem refazer)
- ci: 82868c68f774bd8dca26f59ee0c55a1d682dd0d1 verde
- run 46257089152 (CI) `completed success` em todos os jobs, suíte 1/5 a 5/5, bateria, instalação e teto de pulados; Catraca 46257089168 e Obsoletas 46257089170 verdes no mesmo SHA.
- teste do item: `python3 -m unittest tests.test_conformidade_pareceres.PropriaCopia` OK (1 teste, 10 fixtures, 5 de recusa e 5 de liberação).
- mutantes: `bin/forge-mutante tests/mutantes/v048-faixa-conformidade.json --processos 1` em 82868c68: M1, M6, M2, M3, M4 e M5 morreram (hooks/conformidade.py:4909, 4910, 4912, 4944, 4946, 4950).

## Leitura
- Escopo: um comportamento (Write, Edit, MultiEdit e NotebookEdit de subagente com `agent_id` na sessão do Forge), 26 linhas em `hooks/conformidade.py`, dentro do teto H1. Os limites (Bash, dois agentes do mesmo papel, `.git/` da raiz) estão declarados na docstring, no changelog e em `docs/melhoria/faixa-conformidade.md`.
- Falso positivo: a sessão principal (Jarvis) não traz `agent_id` e fica fora (fixture `raiz-sessao-principal-libera`); a própria cópia com sufixo numerado libera (`propria-numerada-libera`); `$TMPDIR`, scratchpad e a pasta de saída sem `.git` liberam. A decisão é pelo caminho real (`realpath` com `..`, fixture `raiz-relativo-bloqueia`).
- Guardas do diff: as 6 linhas de guarda têm um mutante cada, e o teste é de comportamento (o hook de verdade pelas fixtures), sem ler a fonte.
- Posição na `principal`: antes do `prova_fora_de_projeto`, vale para todo papel, com ou sem lista; `PostToolUse` fica fora por `na_sessao_do_forge`.
- Sonda de leitura (não bloqueante): `fora_da_propria_copia` com a cópia `v048-qa-engineer-fix-tech-lead` (com `.git`) e `forge:qa-engineer` devolve `None`: a regex aceita o `-<papel>` em qualquer ponto do nome. É falso negativo, não falso positivo; a recusa com gatilho é da segurança (A1 de `docs/security/v048-faixa-conformidade.md`, R-SEGURANCA), que cito sem refazer.

## Achados
- A1 (recomendado) hooks/conformidade.py:4946 · a regex do papel casa `-<papel>` em qualquer ponto do nome; ancorar no fim (`-<papel>(-d?[0-9]+)?$`), como pede o A1 da segurança, e uma fixture com o papel no slug da branch.

## Sondas

## Parecer
Aprovado no código e nas práticas: um comportamento, caminho real, mutantes mortos, CI do head verde. O A1 é recomendado aqui porque a recusa já está no parecer de segurança (R-SEGURANCA); a volta única do autor o corrige junto.
