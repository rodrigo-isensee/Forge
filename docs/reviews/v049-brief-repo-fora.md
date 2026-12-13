---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora
commit: a010f9b0a66081f246bb78d19180d302188cf7a3
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1731, PR 1427)

Etapa E1.1731: review do PR 1427 (E1.1726, 1ª parte do cartão BRIEF-REPO-DE-CODIGO-FORA-SEM-PUSH-NEM-CLONE) no head a010f9b0. Por `gh pr view 1427 --json headRefOid`, o head é a010f9b0a66081f246bb78d19180d302188cf7a3, sem commit depois dele.

## Achados
- A1 (bloqueante) skills/checagem-do-brief/por-tema.md:6 · "outro repositório que não o Forge" vale para todo projeto e contradiz a linha 5 ("num projeto, forge-copia clone", clone de revisão) e o envio do parecer (R-REVIEW). A ordem do dono (21:48) diz só "outro repositório": troque por "repositório diferente do que guarda o pedido e os briefs".
- A2 (recomendado) skills/checagem-do-brief/por-tema.md:6 · `git worktree add --no-track -b <b> <destino>` sem ponto de partida cria a branch do HEAD atual; diga a base (`<base>`), como faz a linha 5 com `origin/<base>`.

## Verificações
- ci: a010f9b0a66081f246bb78d19180d302188cf7a3 verde (`gh pr checks 1427`: suíte 1/10 a 10/10, instalação, verificações longas, passos, catraca (conferência) e árvore provada em pass; só `bateria (espera parecer)` pendente, que espera o parecer).
- Diff: 3 arquivos, como o brief diz (por-tema.md +1, tests/test_brief_repo_fora.py +41, changelog.d/v049-brief-repo-fora.md +2). Linha de regra única; abaixo do teto H1.
- R-NEUTRO: a linha nova e o fragmento não citam projeto, nome nem stack (lidos); a suíte do CI, que roda a Neutralidade, está verde.
- Teste falha sem a linha: `python3 -I tests/test_brief_repo_fora.py` no head → `Ran 3 tests ... OK`; com a linha removida de por-tema.md → `FAILED (failures=2, errors=1)` (os 3 testes caem). Arquivo restaurado.
- O teste lê o texto da skill; para regra de texto isso basta (sem guarda de código no diff, sem mutante a declarar).

## Parecer
Reprovado por A1. A regra é a ordem do dono (2026-12-12 21:48), mas o recorte "que não o Forge" a estende a todo projeto: o código de um projeto sempre fica fora do Forge, e então a mesma skill manda, na linha 5, usar `forge-copia clone` (e o clone de revisão `--revisao`) e, na linha 6, não usá-lo; e manda não enviar o parecer, contra R-REVIEW. O caso do dono é o do código num repositório separado daquele onde vivem o pedido e os briefs. Sugestão: reescrever o gatilho nesses termos e manter o teste (os quatro termos seguem valendo). A2 é recomendado e vira cartão se não entrar.
