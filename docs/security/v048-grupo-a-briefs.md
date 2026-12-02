---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-a-briefs
commit: 80c1f172edcf633068ed7ef064d0c2ba43e2e134
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (PR 1134, grupo A, E14.1339)

Diff `81ac7f1a...80c1f172` (18 arquivos; código só em `bin/forge-check` e `bin/forge-testes`).

- ci: 80c1f172edcf633068ed7ef064d0c2ba43e2e134 verde

Lido em `gh pr checks 1134` no head 80c1f172: os checks concluídos e verdes, fora `catraca` (espera o rótulo do dono).

## Gatilhos
Gatilhos: controle do Forge (portão `forge-check pr --previo`, PQ do brief que vai ao shell do executor).

## Verificação
- **Prévio aceita o CI do revisado** (`bin/forge-check:2443-2467`): o `lido` usa só `leu_o_ci` (sha da linha casa o `commit:`) e `leu_o_ci_via` (via descende do sha e o diff só toca `docs/reviews|qa|security`). O que mudou é só o aviso no stderr do `adiar`: o rc do `--previo` não muda e o caminho sem `adiar` segue lendo `ci_verde_no_head`. Sondas no rascunho (`/tmp/claude-0/sec-1134/sonda_previo.py`, pela base do teste novo): linha `- ci:` de outro sha (descendente só de pareceres) → violação PARECER-LE-O-CI e o aviso da suíte segue; `via` que não descende (o pai do `commit:`) → violação e aviso; `via` com código depois do `commit:` → o parecer cai em `desatualizado`. O `--previo` não aceita o CI de um sha que não seja o revisado nem um descendente só de pareceres.
- **Rascunho por agente** (`bin/forge-check:10456-10466`): `pedido` e `branch` passam por `interpolacao_segura` antes; `papel` pela `NOME_SEGURO_DE_BRIEF` (senão `autor`); `TMPDIR` precisa ser absoluto, na forma `raiz` e sem `..` (senão `/tmp`). Nada de `$`, crase ou espaço chega ao shell (`tests/test_rascunho_por_agente.py`, com `/r $(id)` e `/r/../etc`).
- **Corpo literal do D2** (`bin/forge-check:10640-10647`): branch e caminho final pela `valor_de_shell_seguro`; fora da forma, o brief fica com o marcador. A conformidade aceita o caminho literal e recusa o `$TMPDIR` (`tests/test_conformidade_verde.py:682`).
- **Pendente até o PR** (`bin/forge-check:10876`): só com `({}, None)` (o gh disse "sem PR"); gh ausente ou com erro não marca nada. É texto do brief: a conferência da entrega e os checks do head seguem no portão.
- Testes novos rodados aqui: `tests.test_rascunho_por_agente`, `tests.test_conformidade_verde.CorpoDoPrNoBrief`, `tests.test_forge_check_pr.PrevioAceitaOCiDoRevisado`: 8 testes, OK. A suíte inteira está no CI acima.

## Riscos aceitos e ferramentas
Nenhum risco aceito. `gitleaks` e `semgrep` não rodaram nesta passada; o diff não traz segredo nem dependência nova.
