---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora
commit: d7e81eeb61e35dc5833e53267ae06c4c30f9981c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (PR 1427, brief com código em outro repositório, revalidação E1.1736)

Volta 1, head d7e81eeb (`gh pr view 1427`: nenhum commit depois dele). Delta lido por `forge-check parecer delta`: intervalo a010f9b0..d7e81eeb; no domínio só `skills/checagem-do-brief/por-tema.md:6`; fora do domínio `tests/test_brief_repo_fora.py` e `changelog.d/v049-brief-repo-fora.md`. A rodada anterior fica no git (commit 80585920).

- ci: d7e81eeb61e35dc5833e53267ae06c4c30f9981c verde

Gatilhos: controle do Forge (skill de checagem do brief: como o brief manda criar a cópia e enviar)

## Estado dos achados anteriores
- A1 corrigido: a forma local agora é `git worktree add --no-track -b <b> <destino> <base>` (`por-tema.md:6`); a branch não nasce mais do HEAD em uso do dono.
- A2 corrigido: o gatilho passou a ser "repositório diferente do que guarda o pedido e os briefs (fora do repositório de controle do pedido)"; num projeto que guarda os próprios pedidos o item não se aplica e a `:5` (clone de revisão no head remoto) segue valendo.

## Delta
A nova condição não abre envio fora do fluxo: o item continua tirando o envio do brief (sem `git push`, entrega no commit local que o dono envia, pelos hooks dele); no Forge e no projeto que guarda o próprio pedido o código fica no repositório de controle, então o item não troca o clone de revisão pela cópia local (`R-VERIFY`, `R-MAIN`). R-NEUTRO: a linha nova não cita projeto, linguagem nem stack; Neutralidade verde no CI do head.

Prova do teste: `python3 -m unittest tests.test_brief_repo_fora` no head, 5 testes OK; mutante sem a linha `:6` (texto em memória, árvore intacta): `FAILED (failures=4, errors=1)`, os 5 caem.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, teste do módulo e o mutante; suíte inteira pelo CI do head (run 49065720041, headSha d7e81eeb, success). Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem workflow.
