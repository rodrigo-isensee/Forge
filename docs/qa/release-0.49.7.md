---
tipo: qa
contrato: 1
pedido: release-0.49.7
branch: melhoria/v049-release-0497b
commit: 518092b0f86d2e1a3e4f60a15d1448ab36761e3a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: release-0.49.7 (leva origin/main..518092b0, revalidada)

- ci: 518092b0f86d2e1a3e4f60a15d1448ab36761e3a verde

CI de referência: `gh pr checks 1426` no 518092b0: todos concluídos e verdes (suíte 10/10, instalação, pareceres, catraca); só `bateria (espera parecer)` pendente, que espera os pareceres. Revalidação incremental (`forge-check parecer delta`): o domínio do QA mudou em `CHANGELOG.md` e `changelog.d/v049-ritmo-aviso-limite.md`; o resto da leva vale do parecer de 9b6240be (064a36ef). Sem suíte nem mutação aqui (R-QA, classe C).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| a leva é os itens da 0.49.7, com o PR 1424 incluído por decisão do Jarvis (pedido, Histórico 00:01) e o fragmento dele na seção | CT-01: `git diff 9b6240be..518092b0 -- CHANGELOG.md changelog.d`: +1 entrada de `forge ritmo` (limite da conta, v049 E1.1696) em `### Adicionado` da `[0.49.7]`; `changelog.d/v049-ritmo-aviso-limite.md` apagado; só resta `changelog.d/README.md` | fragmento sobrando; item sem entrada | passou (A1 anterior resolvido) |
| versão e CHANGELOG batem | CT-03: `plugin.json` segue 0.49.7 (o commit não o tocou); a seção `[0.49.7]` tem 21 entradas (eram 20) | manifesto divergente | passou |
| cada item com parecer aprovado, sem bug alto aberto; specs de mutante no lugar | CT-02, CT-04: sem mudança de código ou de spec no delta (só CHANGELOG e fragmento); valem do parecer anterior | n/a | passou (herdado, o delta não os alcança) |
| CI do head | CT-05: ver a linha `ci:` | check vermelho | passou |
