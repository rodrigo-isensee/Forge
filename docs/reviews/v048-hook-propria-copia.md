---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-hook-propria-copia
commit: 038916f8d736c79a79bfcbdbc58937cd4f2957ff
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (HOOK-PROPRIA-COPIA, PR 1044, E14.682)

1.ª rodada, delta ac091284..038916f8: `docs/hooks.md` (1 linha, entrada da guarda da própria cópia) e `changelog.d/v048-hook-propria-copia.md`. Só documentação; o código entrou pelo PR 1011.

- ci: 038916f8d736c79a79bfcbdbc58937cd4f2957ff verde
- verificado: `gh pr checks 1044` rc=0 no head 038916f8 (suíte 5/5, instalação, passos, verificações longas, python 3.14, teto de pulados); catraca `--modo regras` verde; `test_docs_metodo_merge`, `test_changelog`, `test_textos_ci_custo`: 109 testes OK (ordem do dono 29/11 20:51).
- conferido contra `hooks/conformidade.py` (`fora_da_propria_copia`, chamada na linha 4952): ferramentas (Write, Edit, MultiEdit, NotebookEdit), `agent_id`, caminho real com `~` e links, sufixo `-<papel>` com `-N`, papel vazio, sessão principal livre e o limite do Bash batem com o código.
- Entregar: o item E14.670 (doc e fragmento) tem o commit 038916f8.

## Achados
- A1 (bloqueante) docs/hooks.md:71 · cita `docs/security/hook-propria-copia-sandbox.md`, ausente no head e na develop (test -e falha); o arquivo só existe na branch melhoria/v048-hook-propria-copia-sandbox (270c3183, sem PR), que cai quando este cartão fechar. Traga o arquivo neste PR ou tire a citação.
- A2 (recomendado) docs/hooks.md:71 · "a pasta de saída de wt/ sem .git" só passa em ~/.forge-contrib/wt/; em <raiz>/.forge/wt/ sem .git o caminho cai no teste da raiz e recusa (conformidade.py:4990-4991). Diga o alcance ou cubra com fixture.

## Sondas
- S1 · test -e docs/security/hook-propria-copia-sandbox.md no head 038916f8 · espera: rc 0 · obtido: rc 1 (arquivo ausente)

## Parecer
Reprovado por A1: a entrada nova, único entregável do PR, aponta para a prova de segurança que não está na base nem no head; ao fechar o cartão, a branch que a guarda sai (Histórico, 29/11 07:31) e a citação fica órfã de vez (o código e as fixtures citam o mesmo caminho). Correção de 1 arquivo: trazer `docs/security/hook-propria-copia-sandbox.md` de `origin/melhoria/v048-hook-propria-copia-sandbox` para este PR. O resto da entrada confere com o código; A2 vira cartão depois do merge.
