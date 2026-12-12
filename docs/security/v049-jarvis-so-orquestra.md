---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-so-orquestra
commit: a55aedd14828700f6d81aacf184e48a466a98c67
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049-jarvis-so-orquestra (E1.1565, PR 1406)

Diff `e6738ce2..a55aedd1`: texto de `agents/jarvis.md` e `agents/agile-coach.md`, dois invariantes novos com o `porque` em `tests/config.json` e o fragmento do changelog. Sem código, hook, workflow, dependência nem segredo.

## Gatilhos
Gatilhos: controles do Forge (texto do agente principal e do agile-coach, invariantes com ID).

## O que saiu do texto e onde o controle continua
- `tests/config.json`: só acréscimos; as 4 linhas removidas são as mesmas entradas reescritas com a vírgula. Nenhum invariante nem `porque` saiu.
- `agents/jarvis.md:39-40` (`## Limites`): intacto; `R-MAIN`, `R-VERIFY`, `R-CONFORMIDADE`, `R-CONTRIB`, `R-COPIA`, `R-CUSTO`, `R-NEUTRO` e "commita só quadro e configuração do time" seguem.
- "integração" tirada do parêntese do técnico: continua do `tech-lead` em `agents/jarvis.md:24` ("versão, merge e integração") e no passo 8.
- "o tech-lead promove e abre o PR da main, e você avisa o dono": continua em `agents/tech-lead.md:44` (abre o PR e para; quem mescla na `main` é o usuário) e em `skills/trabalho-em-paralelo/ritmo-e-corte.md:50`; `R-MAIN` em `agents/jarvis.md:40`.
- "**Economia** (regras 9-11) ... 2 tentativas": a regra e a medida seguem em `docs/economia-de-tokens.md:16`; não é controle de segurança.
- "sem resposta, ficam pendentes" e "a de maior peso primeiro": seguem na linha da diretriz 29/34 do próprio jarvis.md e em `skills/falar-com-o-dono/SKILL.md:18`.
- agile-coach: descrição, "Kanban Method", "amostra mínima" e o parêntese de "fábrica" são texto de apoio; os limites (`agents/agile-coach.md:29-35`: propõe, não edita `CLAUDE.md`, só `KANBAN.md`, `docs/kanban/`, `docs/retrospectivas/`, não implementa código nem testes) ficaram iguais.

## O texto novo abre caminho para pular revisão, selo ou a main?
Não. O agile-coach prepara e confere (`agents/agile-coach.md:26`), mas não ganha escrita: `hooks/conformidade.json` mantém `docs/briefs/` (e as cópias em `~/.forge-contrib`) só para o `jarvis` (VV-2), e o selo continua saindo só de `forge-check brief selar`, que recalcula o sha256 do arquivo e reconfere o brief antes de gravar (`bin/forge-check:11842`); o hash que o coach entrega é só referência, não vale como selo. O hook `agentes` segue exigindo brief selado para disparar especialista. Revisão, QA e segurança (passos 5 e 6) e os rulesets da `develop`/`main` não foram tocados. A parte "o tech-lead acompanha o CI e a junção" (`agents/jarvis.md:21`) fica junto ao "Checks em 15 min" do Jarvis (`:32`) e ao JARVIS-CONFERE-CHECKS-15MIN: há sobreposição, não lacuna. O merge continua barrado por CI e parecer (bateria, `forge-fechar`), seja quem for que acompanhe; ponto de clareza para o review, sem caminho de ataque.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do a55aedd1 todo verde (suíte 1-10, bateria passos/pareceres/verificações longas, catraca, instalação, teto de pulados, árvore já provada); só `bateria (espera parecer)` pendente, à espera deste parecer.
- ci: a55aedd14828700f6d81aacf184e48a466a98c67 verde

Ferramentas: leitura estática do diff e dos pontos de controle (conformidade, selagem, hook de agentes). Sem varredura de segredo nem de dependência: o diff não traz nenhum dos dois.
