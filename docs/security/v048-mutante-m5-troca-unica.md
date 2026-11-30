---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-m5-troca-unica
commit: f1c11762e09d7679b4df97e13651f422ec160ed5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.739, PR 1056, revalidação)

Gatilhos: controle do Forge (spec de mutante lida pela catraca da promoção)

A 1ª rodada (head 45fd575d, parecer reprovado no commit f1c11762) está no git. Esta volta lê só o delta.

Delta lido: `forge-check parecer delta` no intervalo `45fd575d..f1c11762` dá "nenhum arquivo do domínio mudou". O código e a spec são os mesmos da 1ª rodada, então as provas do conteúdo (M5 e M5-2 mortos, 8 de 8 com o forge-mutante da main e da homolog, `por_que_nao_cobre` da main sem exceção) continuam valendo.

Estado dos achados anteriores:
- A1 (bloqueante, corpo do PR sem "Projeto de origem" e "Como medir"): resolvido. O Jarvis editou o corpo do PR 1056 e as duas seções estão lá. No head f1c11762, a `catraca (conferência)` passou (run 46430641399).

CI do head f1c11762 (runs 46430597622 e 46430641399, sem rerun): todos os jobs terminaram verdes (suíte 1/5 a 5/5, bateria python 3.14, verificações longas, passos, instalação, catraca, catraca (conferência)), exceto `bateria (pareceres)`. Esse job cai só por R-REVIEW e R-SEGURANCA, porque o parecer de review e este parecer estavam como `reprovado` no head. A causa é o próprio portão dos pareceres e não o código, e ele só fica verde depois que os pareceres aprovam. Por isso não bloqueia este veredito.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: `forge-check parecer delta`, `gh pr checks 1056` e o log do job `bateria (pareceres)` (job 141889058314).
