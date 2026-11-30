---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-escopo-spec-n
commit: 0951497d9cc7c3d5f3b4497b493e586d7ca8784f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (ENTREGA-ESCOPO-SPEC-N, PR 1032, volta 2, E14.605)

Revisor: security-engineer, não o autor. Delta lido com `forge-check parecer delta`: `0f1092fa..0951497d`. No domínio: `bin/forge-check` (`le_a_pasta_de_casos`) e `tests/test_forge_check_entrega.py`. As specs de mutante ficam fora do domínio. A rodada anterior está no git.

- ci: 0951497d9cc7c3d5f3b4497b493e586d7ca8784f verde

Gatilhos: controle do Forge (conferência da entrega, `forge-check entrega`).

## Estado dos achados anteriores
- A1 (bloqueante) bin/forge-check:11018 · resolvido. A função agora lê a fonte pela árvore sintática (`ast.parse`). A pasta só conta quando é segmento de caminho junto da âncora, por `/` ou por `.glob`/`.rglob`. Comentário, docstring e string solta não contam, e fonte que não compila não lê.

## Conferência do delta
- S7 dá False. S4 a S6 (`test_forge.py`, `test_volta_por_delta.py` e o próprio `test_forge_check_entrega.py`) dão None em `escopo_declarado`, cobertos por `SoTextoNaoLe.test_s4_a_s6_testes_reais_que_so_citam_a_pasta` sobre as fontes reais do head.
- Varredura de todos os `tests/test_*.py` do head contra as 14 pastas de `tests/hooks/`. Só três isentam, e os três leem a pasta de fato:
  - `test_hooks.py` isenta as 14 pastas;
  - `test_pesado_fila.py` isenta `pesado`;
  - `test_textos_dono_f10.py:24` isenta `vigia`.
- Sondas extras de só texto dão False: f-string e código dentro de docstring. As formas `Path(tmp) / "tests/hooks/parecer/…"` e `Path(tmp) / "tests" / "hooks" / "parecer"` ainda isentam, como a docstring descreve (âncora `X / …` com qualquer X). No head, porém, nenhum teste monta repositório temporário com o nome de uma pasta real: os que existem usam `h`, `p` e `x`. Sem caminho de ataque realista hoje, fica como observação, sem achado.
- Os mutantes de `tests/mutantes/v048-entrega-escopo-spec-n-4.json` guardam a barra de caminho e a âncora por nome.
- `python3 -m unittest tests.test_forge_check_entrega`: 14 testes, OK.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas usadas:
- `forge-check parecer delta`;
- sondas locais por chamada direta de `le_a_pasta_de_casos`;
- varredura da heurística contra todos os `tests/test_*.py`;
- o teste do módulo;
- `gh pr checks 1032`.

`gitleaks`, `zizmor`, `actionlint` e Semgrep não foram usados: o delta não traz segredo, dependência nem workflow.
