---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-parecer-qa-autor-da-volta
commit: 9db4a429f9792d2f856fb07f45389ece2ce98513
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049, cartão ENTREGA-PARECER-QA-DO-AUTOR-DA-VOLTA (PR 1578, E1.2659)

Diff de `86a14f29..9db4a429`: `bin/forge-check` (7 linhas: docstring e a chamada de `veredito_trocado` no fim de `parecer_publicado_na_volta`), 7 testes novos em `tests/test_forge_check_entrega.py`, spec nova `tests/mutantes/v049-entrega-parecer-qa-autor-da-volta.json`, o `de:` da guarda "nenhuma versão da pasta troca o veredito de X" atualizado em `tests/mutantes/v049-entrega-volta-pareceres-2.json` e o fragmento do changelog.

## Achados
- A1 (recomendado) bin/forge-check:3759 · `parecer_trazido(raiz, ultimos, head, nome)` roda duas vezes na função (3745 e 3759), cada uma com 2 `rev-parse` e um `merge-base`; guarde o valor numa variável local na 3745 e reuse-o na 3759 (mesmo veredito, menos git).
- A2 (recomendado) bin/forge-check:3759 · afrouxamento real (janela menor da troca de veredito): o título do PR 1578 não traz o destaque `[afrouxa-regra: ...]` que o CLAUDE.md pede e que os PRs recentes usam; incluir com o motivo antes do merge, junto do rótulo do dono.

## Parecer
**Aprovado.**

**Janela da troca de veredito (o que o brief manda conferir).** A 3759 passa a `veredito_trocado` o início `parecer_trazido(...) or base_sha`. `parecer_trazido` (3001) só devolve P quando o blob do arquivo no head é o do último `parecer conferido` que o altera e P é ancestral do head; sem isso devolve `None` e o início continua no Base-sha. Ou seja: a janela só começa em P quando o parecer é o trazido, e fora disso fica como antes. `veredito_trocado` inclui o próprio P nas versões (`[de] + rev-list de..head`), então um outro arquivo da pasta que já reprova o mesmo `commit:` na árvore de P continua contando; a troca depois de P também conta. P anterior ao Base-sha só alarga a janela (falha fechada). As guardas que vêm antes (autoria do papel, registro do `publicar` com o sha256 do texto, superado, CR no frontmatter) seguem iguais e correm antes da 3759.

**Testes (checklist 7, 11, 12).** Há o caminho feliz (reprova e depois aprova o mesmo X2, conferido, cumpre) e os 6 ramos de falha: sem a linha conferida, conferido do reprovado, sem registro do aprovado, registro de outro papel, texto mudado depois da publicação, troca depois de P. Os 7 testes são de comportamento (rodam o `entrega`) e não leem a fonte. Rodei os 7 e o teste anterior da troca sobre o mesmo commit: `Ran 8 tests ... OK`.

**Mutantes (spec do pedido e a guarda reajustada).** Rodei `bin/forge-mutante --processos 1` na spec nova: as duas trocas em `bin/forge-check:3759` (início de volta ao Base-sha; o trazido dispensando a troca) morreram. A guarda "nenhuma versão da pasta troca o veredito de X" de `v049-entrega-volta-pareceres-2.json` também morreu com o `de:` novo. A linha de guarda mudada é uma só, com dois mutantes que a cobrem nas duas direções.

**Afrouxamento real: sim.** Com o parecer trazido, um veredito trocado sobre o mesmo `commit:` em versão da pasta anterior a P, que antes deixava o parecer fora do declarado, agora deixa de contar. O limite é que P seja um `parecer conferido` do Jarvis no Histórico com o blob exato do head, e a troca de P em diante continua barrada. É o que o cartão pede (a troca só deixa de contar quando o parecer foi conferido pelo Jarvis; Histórico de 2026-12-16 14:10, PR 1561), e por isso o rótulo `afrouxa-regra` que a catraca pede tem motivo real. A decisão do rótulo é do dono (`R-CONFORMIDADE`); o destaque no título está em A2.

**Regras e tamanho.** São 7 linhas de código, um comportamento só (H1). Sem workflow tocado, sem dependência nova, sem custo (`R-CUSTO`), neutro (`R-NEUTRO`). O fragmento `changelog.d/` está presente e os commits seguem Conventional Commits em português. Não há regra "ferramenta" a citar além do CI. O A1 e o A2 não bloqueiam: não são defeito provado (`R-REVIEW`).

**CI.** `gh pr checks 1578` no head 9db4a429 mostra todos os checks concluídos e verdes: suíte 10/10, instalação, mutação das duas specs, teto de pulados, bateria (passos, verificações longas, python 3.14), catraca (conferência). Ficam de fora só a `bateria (espera parecer)` e a `catraca` (espera rótulo), que esperam o parecer e o rótulo.

- ci: 9db4a429f9792d2f856fb07f45389ece2ce98513 verde
