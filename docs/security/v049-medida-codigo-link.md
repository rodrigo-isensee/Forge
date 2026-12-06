---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-medida-codigo-link
commit: 14d4784659013526a4dc6fbc949d812848ffbb90
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1274, MEDIDA-DE-CODIGO-ESCAPA, E1.683)

Escopo: a medida do H1 (`contagens_do_intervalo(..., modos=True)`, `forge_tamanho.com_modos`, `conta`, `linhas_de_codigo`) e os chamadores (abertura, volta, `pr`, `pronto`, catraca `violacoes_do_tamanho`, `forge-fechar`), no diff `b190a739...14d47846`. CI do head: suíte, bateria, catraca e instalação verdes; pendentes só os checks que esperam parecer e rótulo.

## Gatilhos
Gatilhos: controle do Forge (medida do teto H1 e catraca do PR)

## Achados
- A1 (bloqueante) bin/forge-check:2753 · explorável: S1. O `.gitmodules` do próprio PR com `ignore = all` some o gitlink do `--numstat` e do `--raw` (2763): a medida dá 0 e o PR passa do teto sem `teto: excedido`. Correção: `--ignore-submodules=none` nas duas chamadas e teste com esse `.gitmodules`.

## Sondas
- S1 · repo com .gitmodules [submodule lib] path=vendor/lib ignore=all e update-index --add --cacheinfo 160000,<base>,vendor/lib; contagens_do_intervalo(base, HEAD, tres_pontos, estrito, modos) e linhas_de_codigo · espera: vendor/lib marcado gitlink, 151 · obtido: só .gitmodules (4,0), 0

## Detalhe dos achados
**A1.** Evidência: `bin/forge-check:2753` (`--numstat`) e `bin/forge-check:2763` (`--raw`), sem `--ignore-submodules`; o git lê o `ignore` do `.gitmodules` da árvore de trabalho também no diff entre commits, e na catraca do CI a árvore é a do head do PR. Caminho de ataque: o autor do item (agente numa `melhoria/*`) inclui um `.gitmodules` com `ignore = all` e o gitlink (em `vendor/` ou mesmo em `bin/x`, sonda repetida: também 0); abertura, volta, `pr`, `pronto` e catraca medem 0 linhas e não pedem a exceção do H1, exatamente o que o PR diz fechar ("gitlink conta em qualquer pasta"). Severidade: média (contorno de controle de governança, sem segredo nem execução remota). Correção mínima: acrescentar `--ignore-submodules=none` às duas chamadas de `contagens_do_intervalo` (a opção de linha de comando vence o `.gitmodules`; conferido no git 2.53: com ela, `vendor/lib` volta no `--numstat` como `1 0` e no `--raw` como `:000000 160000 ... A`) e um teste em `NaAbertura` com o `.gitmodules` `ignore = all`. Esforço: P. Dono: o autor do PR (forge-check e forge_tamanho).

**Cartão (fora do delta, não bloqueia):** código em `docs/` não conta para `e_codigo` (anterior a este PR); por isso o atalho simbólico `bin/t.md` para `docs/t.py` e o de pasta `hooks/lib.d` para `docs/lib` medem 0 (sondados). O atalho não acrescenta capacidade: o mesmo código já roda chamado direto de `docs/`, com a linha da chamada contada. Fica para a matriz da família (dimensão "código executável fora das pastas de código"), dono `software-architect`.

Sem achado nas demais dimensões pedidas: renomeação (`--no-renames` nas duas chamadas, vira remoção e inclusão contadas); modo trocado (100644 para 100755 não muda código; arquivo para atalho simbólico `T` sai marcado e conta 151 onde o nome conta); extensão estranha em `bin/` e `scripts/` (conta, menos `.md`); `--raw` que falha (None, falha fechada, coberto por `test_git_que_nao_le_os_modos_recusa`); divergência `--raw` × `--numstat` (mesmo `rev`, mesmo `--no-renames`, pareamento posicional dos campos `-z`; a única divergência achada é a de A1, em que os dois omitem juntos).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas locais em repositório descartável no scratchpad, chamando o módulo do head. Ferramentas de varredura não usadas (mudança sem dependência, segredo nem workflow).
