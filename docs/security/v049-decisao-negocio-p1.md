---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-p1
commit: 04a852c3c64e45e2cc669c1675246e2efa32922e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (E1.2520, PR 1560, revalidação)

Escopo: só o delta 956b5a98..04a852c3 (commit 04a852c3, E1.2517). `forge-check parecer delta` desde o parecer anterior (4047cc50) lista no domínio `agents/security-engineer.md`, `skills/kanban-scrum/SKILL.md` e `skills/kanban-scrum/movimento.md`; fora do domínio, `tests/test_teste_de_negocio.py`. A rodada anterior fica no git (0f79aa5a).

ci: `gh pr checks 1560` no head 04a852c3 (run 49754772462): bateria (pareceres, passos, python 3.14, suíte verde falta parecer, verificações longas), catraca e catraca (conferência), instalação 3.14, mutação (lista e diff), suíte 3.12 partes 1 a 10/10, teto de pulados e árvore já provada em `pass`; os `skipping` são os jobs de push na develop e a cobertura informativa; pendente só `bateria (espera parecer)`, à espera dos pareceres.

## Gatilhos
Gatilhos: controles do Forge (texto do agente de portão de segurança e da skill que encaminha achado).

Delta lido:
- A1 (E1.2510): fechado. `skills/kanban-scrum/SKILL.md:78` e `agents/security-engineer.md:35` agora dizem que o achado de segurança com caminho de ataque segue `R-SEGURANCA` (bloqueante ou aceite em `docs/security/aceites/`) e não vira `(negocio)`; a `DECISÃO DO DONO` deixa de servir de atalho ao aceite formal de risco. `tests/test_teste_de_negocio.py:53-58` prende a ressalva nos dois textos (CI verde).
- Corte "Você propõe; o dono do artefato implementa." (linha 7): o limite segue em `agents/security-engineer.md:33` ("Não altera código de produção nem workflow: propõe") e na skill `cyber-security` ("Limites"). Sem perda de controle.
- Corte "Seu parecer é sobre o commit final." (responsabilidade 5): o vínculo do parecer ao head segue em `agents/security-engineer.md:15` (`commit` = o Revisar-sha) e na validade presa ao domínio (`R-REVIEW`, linha 18); o `forge-check parecer` confere o commit. Sem perda.
- "de forma defensiva e estática" para "defensivo e estático" (linha 3): só redação; a lista de gatilhos da descrição e o portão (`R-SEGURANCA`) seguem inteiros, e a seção "Postura" não mudou.
- `skills/kanban-scrum/SKILL.md:67,86` e `movimento.md:6`: o registro de retrabalho e o custo do trecho mudam de lugar sem perda; não tocam gatilho nem portão.

Nenhum gatilho nem controle saiu no delta.

## Achados

## Sondas

## Detalhe dos achados
Sem achado novo. A1 da rodada anterior: fechado no 04a852c3.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: só leitura e diff locais; varredura de segredos e de dependências não se aplica (texto de agente e de skill e um teste sem dependência nova).
