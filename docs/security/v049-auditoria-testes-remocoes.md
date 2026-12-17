---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-remocoes
commit: 73e87adfdc072363e799590f52fe30f6ca4a13c1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (E1.2544, PR 1561, auditoria dos testes: juntar, tirar ou manter)

Primeira rodada, sobre o diff `32744177..73e87adf`: `docs/qa/auditoria-testes-2611-remocoes.md` (novo) e `changelog.d/v049-auditoria-testes-remocoes.md` (novo). Pergunta da etapa: a auditoria só propõe, sem remover controle?

## Gatilhos
Gatilhos: nenhum tocado no diff; a etapa existe porque o documento propõe afrouxar testes de controle (T-9, F-1).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Conferido, por leitura no Revisar-sha:
- O diff toca só os dois arquivos novos de documentação; `git diff --quiet 32744177 73e87adf -- tests bin hooks .githooks .github agents skills docs/regras scripts` sai 0: nenhum teste, hook, workflow, regra, script nem `tests/config.json` muda.
- `testes_fora_do_ci` em `tests/config.json` segue `{}`: nada saiu do CI.
- Cada proposta de tirar ou juntar (T-1 a T-10, F-1, F-2) termina numa pergunta ao dono, sem decidir (`R-DECISAO`); o próprio texto declara que nada foi removido nem alterado (`docs/qa/auditoria-testes-2611-remocoes.md:3-5` e a seção 4).
- T-9, os módulos que guardam o piso de fixtures por família dos hooks de controle, vem como manter no CI (`docs/qa/auditoria-testes-2611-remocoes.md:44`), e a alternativa só com teste novo do piso por família no CI; é a posição correta de segurança.
- F-1 (tirar `ConferirTodas` do PR para o ciclo diário) e T-8/T-10 (patches e pre-push opt-in) são propostas; se o dono aceitar alguma, o PR que a aplicar é afrouxamento de controle e pede parecer de segurança próprio, com o título marcado (`R-CONFORMIDADE`).
- Documento sem segredo, sem URL interna nem dado pessoal; sem caminho de ataque.

O A1 do review (frontmatter em `docs/qa/`) é de formato, não de segurança; a correção de lugar ou cabeçalho não muda este parecer se não tocar controle.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do Revisar-sha (run 49770872301) concluído e verde. Varredura de segredos, SAST e linter de workflow ausentes do PATH neste ambiente (lacuna; o diff é só texto, sem efeito no veredito).
