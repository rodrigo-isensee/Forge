---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-p1
commit: 4047cc50992b4c774d8a525860e8b546b2ecadd6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (E1.2510, PR 1560)

Escopo da etapa: os cortes compensatórios em `agents/security-engineer.md` e nos outros agentes (jarvis, qa-engineer, tech-lead, ux-designer) e em `skills/kanban-scrum/` não tiram gatilho de segurança. Diff lido inteiro (base 327441778853614a630ebf1ccdb00d97a6c37bb8 até o Revisar-sha, 9 arquivos).

## Gatilhos
Gatilhos: controles do Forge (texto dos agentes de portão e da skill que encaminha achado).

Resultado do foco:
- `agents/security-engineer.md:3`: a lista de gatilhos da descrição segue inteira (autenticação, dados pessoais, segredos, dependência nova, banco, CI/CD, Docker, controles do Forge) e o portão segue citado (`R-SEGURANCA`); o corte tirou só o caminho `docs/security/`, que segue no corpo (responsabilidade 3 e `Limites`, linha 34).
- `agents/security-engineer.md:30,33,35`: cortes de redação; `R-SEGURANCA`, `R-DECISAO` e o risco aceito como decisão do usuário seguem.
- `agents/tech-lead.md:3`: sai "com o QA e a segurança" da descrição; o corpo mantém a passada junto da segurança (`agents/tech-lead.md:14`) e a citação do parecer do `security-engineer` (`agents/tech-lead.md:49`).
- `agents/qa-engineer.md`: os casos de abuso com gatilho (linha 13), a passada em paralelo à segurança (linha 15) e o "não declara seguro" (linha 27) seguem.
- `skills/kanban-scrum/SKILL.md`: o passo "só fecha o pai com bloqueantes, críticos e altos fechados" saiu; a garantia segue em `docs/regras/R-QA.md:16`, e o portão de segurança vem do parecer, não desse passo. O trecho do custo mudou para `movimento.md` sem perda.
- A lista de gatilhos e o critério de bloqueio, na fonte (`docs/regras/R-SEGURANCA.md`), não foram tocados.

Nenhum gatilho saiu. Resta uma ambiguidade nova (A1), que não abre bypass: o merge segue preso ao parecer de segurança e ao aceite do usuário em `docs/security/aceites/`, que a ferramenta confere.

## Achados
- A1 (recomendado) skills/kanban-scrum/SKILL.md:78 · o teste de negócio manda (b) quem vê o quê e (c) dado pessoal para `(negocio)` sem cartão, sem ressalvar o achado de segurança com ataque; contradiz agents/security-engineer.md:13 e R-SEGURANCA (só privacidade sem ataque é negocio)

## Sondas

## Detalhe dos achados
**A1.** Evidência: `skills/kanban-scrum/SKILL.md:78` e `agents/security-engineer.md:35` (teste de negócio "sim ou dúvida, `(negocio)`, sem cartão") contra `agents/security-engineer.md:13` ("achado de segurança vira cartão ao dono do artefato") e `docs/regras/R-SEGURANCA.md:15` ("sugestão de privacidade sem ataque: `(negocio)`"). Caminho: um bloqueante de segurança provado sobre controle de acesso ou exposição de dado pessoal responde "sim" às perguntas (b) e (c); pelo texto novo, ele não vira cartão nem brief até a `DECISÃO DO DONO`, e a frase "sem a linha, não é aceito como recomendado" sugere que a linha do dono o rebaixa, um atalho fora do aceite formal de risco. O merge segue barrado pelo parecer, então o efeito é atraso da correção de segurança e um texto que convida a pular o aceite, não bypass. Severidade: baixa. Correção mínima: na linha 78 da skill e na linha 35 do agente, ressalvar que o achado de segurança com gatilho e caminho de ataque segue `R-SEGURANCA` (bloqueante e cartão ao dono do artefato) e que a `DECISÃO DO DONO` não substitui o aceite de risco em `docs/security/aceites/`. Esforço: P. Dono: autor da branch (o agente que escreveu o E1.2502).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do PR 1560 no Revisar-sha verde (suíte 10/10, bateria, catraca, instalação, mutação); falta só `bateria (espera parecer)`, que espera os pareceres. Teste novo `tests/test_teste_de_negocio.py` coberto pelo CI. Ferramentas: só leitura e diff locais; varredura de segredos e de dependências não se aplica (só texto de agentes e um teste sem dependência).
