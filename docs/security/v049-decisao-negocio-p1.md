---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-p1
commit: a60ed224eee73754391f3fbfeae03c19c769c76f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (E1.2535, PR 1560, revalidação)

Escopo: só o delta 04a852c3..a60ed224 (commit a60ed224, E1.2525). `forge-check parecer delta` desde o parecer anterior lista no domínio só `skills/kanban-scrum/SKILL.md`; o resto do intervalo são pareceres de review e QA (fora do domínio). A rodada anterior fica no git.

ci: `gh pr checks 1560`, run 49790505086 no head 64b81c6b (a60ed224 mais os pareceres de review e QA; a árvore de código é a mesma): bateria (pareceres, passos, python 3.14, suíte verde falta parecer, verificações longas), catraca e catraca (conferência), instalação 3.14, mutação (lista e diff), suíte 3.12 partes 1 a 10/10, teto de pulados e árvore já provada em `pass`; os `skipping` são os jobs de push na develop e a cobertura informativa; pendente só `bateria (espera parecer)`.

## Gatilhos
Gatilhos: controles do Forge (skill que encaminha achado ao teste de negócio).

Delta lido:
- `skills/kanban-scrum/SKILL.md:78`: a ressalva "Achado de segurança com caminho de ataque segue `R-SEGURANCA` (bloqueante ou aceite em `docs/security/aceites/`) e não vira `(negocio)`" passa do meio para o fim do parágrafo do teste de negócio, com o texto idêntico. No fim, ela vem depois de "Sem a linha `DECISÃO DO DONO`, não é despachado..." e fecha o parágrafo como exceção ao fluxo `(negocio)`; não há leitura em que a `DECISÃO DO DONO` substitua o aceite formal em `docs/security/aceites/`. Sentido mantido, sem ambiguidade.
- `agents/security-engineer.md:35` não mudou no delta: a ressalva espelhada segue inteira.
- `tests/test_teste_de_negocio.py:52-58` prende a ressalva literal nos dois textos; rodado localmente no a60ed224 mais pareceres: 4 testes, OK.

A1 (rodada E1.2510): segue fechado. Nenhum gatilho nem controle saiu no delta.

## Detalhe dos achados
Sem achado novo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: só leitura e diff locais; varredura de segredos e de dependências não se aplica (só texto de skill mudou).
