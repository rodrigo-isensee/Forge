---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-reverte-1432
commit: ffc8a50407fa4a262ecf5afa85a83d4b9f1194e0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (reversão do PR 1432, PR 1444)

Etapa E1.1828, brief v049-tech-lead-987, head ffc8a504, base 506a8c88. Primeira rodada. Autor E1.1817, pela decisão do dono A de 13/12.

- ci: ffc8a50407fa4a262ecf5afa85a83d4b9f1194e0 verde
- suíte: ffc8a50407fa4a262ecf5afa85a83d4b9f1194e0 rc=0 módulos=test_catraca,test_catraca_autoria

## Parecer
Aprovado. O commit 21301291 é a reversão exata do merge 506a8c88: `git diff 506a8c88^1 21301291` sai vazio, ou seja, a árvore volta à do primeiro pai (4a108a57). O ffc8a504 só acrescenta o fragmento `changelog.d/v049-reverte-1432.md`, que diz o motivo e que a exigência volta depois. Juntos, o diff contra a base tira 770 linhas e acrescenta 14. Saem a exigência de publicação na `tests/catraca.py`, os testes dela em `test_catraca.py` e `test_catraca_autoria.py`, as specs `tests/mutantes/v049-e1819-{4,5,6}.json`, os três pareceres do PR 1432 e o fragmento dele.

- Antes de começar: `gh pr view 1444 --json headRefOid` deu ffc8a504, o Revisar-sha, sem commit depois dele.
- CI: todos os checks dos runs 49140502781, 49140502841 e 49145701999 estão verdes no ffc8a504 (as 10 partes da suíte, instalação, verificações longas e catraca/conferência). Só falta `bateria (espera parecer)`, que espera os pareceres.
- Mutação: a cobertura do autor (`forge-cobertura-...-tech-lead.log`) dá rc=1. É o esperado numa reversão: o que aparece são só `spec removida` (as 3 specs) e `apagada` (8 linhas de guarda da catraca), sem guarda nova ou mudada sem mutante.
- Suíte do item: o log de pronto do Controlador dá `python3.14 rc=0` nos afetados. O python3.12 não está na máquina e ficou com o CI, que está verde nas 10 partes. Minha rodada local de `test_catraca` com `test_catraca_autoria` estourou o teto de 170 s e não conta como prova.
- Referências soltas: `test_catraca_autoria.py` continua no head (a reversão só tira os testes que o 1432 pôs nele), e as specs `v049-e1819-1` e `-2` que o citam são anteriores ao 1432. Nenhum arquivo do head cita as specs removidas.
- Afrouxamento: o título traz `[afrouxa-regra: R-CONFORMIDADE R-QA]` e o motivo, como pede a decisão do dono de 13/12. O PR foi aberto por `gh pr create --draft`, com a autorização dessa mesma decisão. O rótulo é do Jarvis depois das revisões.
- Regras de leitura do `praticas.md` que alcançam o diff: nada a apontar. A mensagem do commit de reversão traz o sha revertido e o motivo, e o fragmento fica em `changelog.d/`. O critério de reversão é a volta da exigência depois do conserto do registro de autoria (M9.1).
