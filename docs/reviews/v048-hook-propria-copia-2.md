---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-hook-propria-copia-2
commit: c817c683a5283956bc226dbead74a593714c79a6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.731, PR 1053, 1ª rodada)

Escopo: `docs/hooks.md:71` (entrada nova HOOK-PROPRIA-COPIA) e o fragmento `changelog.d/v048-hook-propria-copia-2.md`; classe T, só texto, sem guarda de código mudada nem mutante a declarar.

## Parecer
Na 1ª rodada, reprovado só pelo A1 (bloqueante, `.github/pull_request_template.md:1`: o corpo do PR 1053 não tinha "Projeto de origem" nem "Como medir", e `catraca (conferência)` ficou vermelho no c817c683; R-CONTRIB, log do job 141868311784). O A1 está no texto do PR e não no diff: a correção é editar o corpo, sem commit novo, e a revalidação lê só o CI.

O texto confere com o código (`hooks/conformidade.py` no c817c683):
- Alcance: a guarda roda só com `externo is False` (pasta corrente fora de projeto), raiz no clone do Forge, fora do `PostToolUse`, com `agent_id` e para as ferramentas de `FERRAMENTAS_DE_ARQUIVO` (Write, Edit, MultiEdit, NotebookEdit; linhas 57 e 4950). Isso bate com "com ela num projeto, valem as regras dele" (`identificar_sessao`, 4379-4380) e com a sessão principal fora do alcance.
- `fora_da_propria_copia` (4977-4991): o caminho real usa `expandir_home` e `realpath`, e conta só a cópia com `.git` sob `.forge/wt/` ou `.forge-contrib/wt/`. O sufixo é `-<papel>(-<n>)?$`, então `<branch>-c2` recusa o próprio dono. Fora de uma cópia, recusa tudo o que fica sob a raiz, o que bate com "sob a raiz, só a cópia própria libera" (`.forge/wt/` sem `.git` e `.forge/run/` recusam). Fora da raiz, não age. O nome bate com o `nome_unico` do `bin/forge-copia` (CLONE-NOME-UNICO).
- Limite do Bash: a guarda não tem ramo Bash, e o texto o declara na raiz e na cópia alheia.

Achados das três revisões do PR 1044, todos fechados no texto:
- review A1 e QA A2: a citação ao `docs/security/hook-propria-copia-sandbox.md` saiu da entrada.
- review A2 e QA A1: o alcance sob a raiz e a pasta de saída sem `.git` estão descritos como o código age.
- segurança A1: o limite do Bash está com a frase que ela sugeriu.
- segurança A2: o texto tem o qualificador "pasta corrente fora de projeto".

Fixtures `propria-copia-*`: são 14, presentes em `tests/hooks/conformidade/`.

CI no c817c683 (`gh pr checks 1053`): a suíte 3.12 (partes 1 a 5), a bateria (passos, python 3.14, verificações longas), a instalação, o teto de pulados e a árvore já provada estão verdes. `catraca` está fora da linha do CI (espera o rótulo). `catraca (conferência)` está vermelho por A1, e por isso não há linha `- ci:` nesta rodada.

## Revalidação (2ª rodada)
- delta lido: `forge-check parecer delta` deu o intervalo `c817c683..6606959d` e "nenhum arquivo do domínio mudou"; o commit seguinte (`80767bdd`) só grava `docs/security/v048-hook-propria-copia-2.md`. Critério: o mesmo da 1ª rodada, sem `critério mudou:`.
- A1 fechado: o corpo do PR 1053, editado com `gh pr edit`, traz `## Projeto de origem` e `## Como medir`; `catraca (conferência)` e `catraca` estão verdes no head `80767bdd`.
- CI no head `80767bdd` (`gh pr checks 1053`): suíte 3.12 partes 1 a 5, bateria (passos, python 3.14, verificações longas), instalação, teto de pulados, árvore já provada, catraca e catraca (conferência) verdes. Vermelhos só `bateria (pareceres)` e `bateria`, pelo R-REVIEW sobre este parecer ainda reprovado (log do job 141904102121).
- ci: c817c683a5283956bc226dbead74a593714c79a6 verde via 80767bdd2447b8c29e940bafbf73e42a16c631f6

Veredito: aprovado no c817c683 (código), sem achado novo.
