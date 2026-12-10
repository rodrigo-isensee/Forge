---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-qa-mock-contrato
commit: 94e93932c575987dd6dfffc87ade7896e5f404ae
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1316, mock do consumidor com contrato mudado, E1.948), revalidação

Volta por delta: a rodada anterior (aprovada no head 6e4c74c7) fica no git. Head novo 94e93932, merge da `develop` (d818a600) com conflito em `bin/forge-testes` resolvido.

Gatilhos: mapa de seleção de testes do Forge (`bin/forge-testes`, controle que decide o que roda no envio).

## Delta lido
- `forge-check parecer delta` (6e4c74c7..94e93932, sem o que veio da base): no domínio, só `bin/forge-testes`.
- `git show --cc 94e93932 -- bin/forge-testes`: a resolução mantém as duas linhas, a da branch (`bin/forge-testes:280-281`, `skills/qa-testing/SKILL.md`) e a da `develop` (`:282`, `skills/qa-testing/comandos.md`), ambas antes da regra de grupo de `skills/qa-testing/` (`:283`); como a primeira regra que casa vence, cada arquivo segue com um superconjunto do que a regra de grupo daria.
- `git diff d818a600 94e93932 -- bin/forge-testes`: só as duas linhas da branch sobre a `develop`; o resto do delta (vermelho por teste, regras novas do mapa) é código da `develop`, já revisado no PR de origem.
- Nenhum módulo sumiu do mapa: os nomes `test_*` das linhas removidas no diff 6e4c74c7..94e93932 estão todos nas linhas acrescentadas.
- Rodei `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_qa_mock_contrato` (8 OK) e conferi a sintaxe do `bin/forge-testes` (`ast.parse`).
- CI do PR no head 94e93932 (run 48051603027): suíte 10/10, teto de pulados e árvore provada `pass`; só a bateria espera o parecer.
- ci: 94e93932c575987dd6dfffc87ade7896e5f404ae verde

Achados anteriores: nenhum.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varredores de segredo, workflow e dependências não rodados: o delta não toca nenhum desses.

## Parecer
Aprovado no head 94e93932: a resolução do conflito só junta as duas regras do mapa, sem tirar módulo nem mudar a ordem que decide o que roda.
