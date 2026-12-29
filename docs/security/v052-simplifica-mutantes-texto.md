---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-mutantes-texto
commit: 979d14a1812d7a4d58d8682c40136e21bcf962a5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, texto dos mutantes (E900.625, PR 1932)

Gatilhos: nenhum

- ci: 979d14a1812d7a4d58d8682c40136e21bcf962a5 verde

afrouxamento real: não. O texto passa a pedir o que a ferramenta já aplica; nenhum controle fica mais fraco.

## Resumo
O diff muda só texto em `agents/tech-lead.md`, `agents/qa-engineer.md` e `skills/qa-testing/SKILL.md`, mais o fragmento de changelog. Nenhum arquivo de `PROTEGIDOS` (`tests/catraca.py:48`) nem `tests/config.json` está no diff. Sem achado.

## O que foi conferido
- **De 8 para 16 mutantes por spec** (`agents/tech-lead.md:27`): é o limite da ferramenta (`bin/forge-mutante:190`, aplicado em `bin/forge-mutante:451`) e o que a skill já dizia. O número só decide quando a lista se divide em outro arquivo; a cobrança segue por guarda mudada, e o excedente vai para a segunda spec. Não se pede menos prova.
- **Um mutante por operando** (`agents/tech-lead.md:27`, `agents/qa-engineer.md:22`, `skills/qa-testing/SKILL.md:76`): acrescenta exigência ao texto e bate com `bin/forge-mutante:82`, para a condição nova de raiz `and` ou `or`.
- **`--cobertura --base` sem SPEC** (`agents/tech-lead.md:26`): a ferramenta já recusa os dois juntos (`bin/forge-mutante:2070`).
- **Spec inteira na entrega**: a conferência da entrega recusa a rodada com `--ids` ou com `--base` (`bin/forge-check:4881` a `bin/forge-check:4884`). A rodada dirigida continua só na volta.
- **Frases encurtadas**: seguem no texto a saída da rodada colada no parecer, o sobrevivente que bloqueia, a guarda sem mutante como achado, a linha `base=` na volta, o teste de comportamento do ramo de falha, a leitura da fonte que não conta como teste, o ambiente limpo com `-I` no subprocesso e a lista igual à do QA. Nenhuma trava saiu.

## Riscos aceitos e ferramentas
Nenhum risco a aceitar. Leitura do diff contra o código das ferramentas; de `tests/test_forge.py`, só as classes que leem agentes, skills, regras e invariantes: 35 testes, todos verdes. A suíte e a mutação são as do CI. O efeito do texto no comportamento dos agentes não foi medido.
