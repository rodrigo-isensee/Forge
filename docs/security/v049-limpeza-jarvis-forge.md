---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-limpeza-jarvis-forge
commit: be70fd31399f8c81fe93644863b166168a48ce05
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1329, LIMPEZA-CLONES-VELHOS, PR-9), volta 2

Etapa E1.1019. Revalidação por delta: `forge-check parecer delta` de ecd32548..be70fd31 (sem o que veio da develop); no domínio só `bin/forge-testes`. A rodada anterior fica no git (parecer aprovado no head ecd32548).

Gatilhos: remoção de pasta fora do sandbox, execução de ferramenta da fábrica fora do sandbox ao fechar a sessão.

## Resumo
O delta é o merge da develop (PRs 1319, 1320, 1324, 1325 e 1327) em be70fd31. A resolução do autor (`git show --remerge-diff be70fd31`) toca só a entrada `bin/forge-copia` do `MAPA` em `bin/forge-testes:233`, pela união: `test_forge_copia_worktree_msg` (da develop) e `test_jarvis_forge_limpeza` (do PR). Contra a develop (545340c1), `bin/forge-testes` difere só nessa entrada e na de `scripts/jarvis-forge` do próprio PR; nenhum teste saiu do mapa, nenhuma guarda afrouxada. `scripts/jarvis-forge` e `tests/test_jarvis_forge_limpeza.py` sem mudança desde ecd32548: o código revisado na volta 1 é o mesmo.

Achados anteriores: A1 (bloqueante) segue corrigido; o cartão G1.2 de `bin/forge-copia:599` segue aberto, sem bloquear.

CI: no head be70fd31 (runs 48116880795 e 48116880742) a bateria, a suíte (10 partes), a instalação e a catraca estão `pass`; só `bateria (espera parecer)` está pendente, à espera dos pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta; com `FORGE_SUITE_PROCS=1`, um por vez, `tests.test_jarvis_forge_limpeza` (13, OK) e `tests.test_testes_tocados` (219, OK, 1 pulado). A suíte inteira fica no CI.
