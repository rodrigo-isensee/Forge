---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-simplifica-ci-lote3
commit: 0c7acb32f5908126342c9d56ef5032a641bdd094
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (simplifica-ci-lote3, PR 1618)

Etapa E1.3088. Diff lido: `4b9cdc023..0c7acb32f` (3 arquivos: `docs/regras/R-REVIEW.md`, `skills/ci-cd/SKILL.md`, `changelog.d/v049-simplifica-ci-lote3.md`). Nenhum código, hook, workflow nem teste mudou.

## Gatilhos
Gatilhos: texto de regra com ID (R-REVIEW), skill de CI (ci-cd).

## Afrouxamento
Não há afrouxamento real. Conferido frase a frase:
- `docs/regras/R-REVIEW.md:11`: a frase "a instância autora não revisa o próprio cartão" só mudou de item (era o item 3, apagado) e segue protegida em `tests/config.json:508`; "Gatilhos de segurança (`R-SEGURANCA`)" virou "Gatilhos de `R-SEGURANCA`" e "qualquer classe" virou "toda classe", mesmo alcance.
- `docs/regras/R-REVIEW.md:12`: acrescenta que diff que afrouxa leva o rótulo `afrouxa-regra`; aperta, não afrouxa ("aprovado segue sozinho" não dispensa o rótulo).
- `docs/regras/R-REVIEW.md:15`: só tira "o parecer" do começo da frase; validade presa ao domínio intacta.
- `skills/ci-cd/SKILL.md:58`: os 3 passos da simulação de merge e o aviso do clone sem refs remotas saíram para `skills/qa-testing/comandos.md:44-51`, onde o texto já existe completo (mesmos passos e a conferência `git rev-parse refs/remotes/origin/<base>`); a skill passa a apontá-lo.
- `skills/ci-cd/SKILL.md:34-36`: nova seção "Falha de CI" manda ler a falha pelas anotações do check-run (leitura, `gh api` GET) e registra que o log vem de host fora da allowlist; não pede alargar a allowlist da rede nem usar token com mais escopo, coerente com o limite de `R-CONFORMIDADE` da linha 32.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Caminho de ataque considerado e descartado: um agente que lesse a nova "Falha de CI" como licença para pedir o host de logs na allowlist; o texto diz o contrário (por isso usa as anotações), então não há caminho realista.

Suíte: CI do PR 1618 no head `a5020b55` (que difere do Revisar-sha `0c7acb32` só por commits de parecer de review e QA) todo verde, suíte 10/10, instalação, mutação, catraca e bateria inclusos.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varreduras de segredo e de workflow não se aplicam (sem workflow nem código no diff); as ferramentas delas não estão no PATH deste ambiente (lacuna registrada, sem instalar).
