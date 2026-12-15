---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-dir27-aviso-main-verde
commit: f8c8fdde6ec2ff782804013edd62e26a5ef98452
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049, PR 1493 (DIR-27-AVISO-MAIN-VERDE)

Etapa E1.2223. Lido o diff `614739fa..f8c8fdde` (`skills/trabalho-em-paralelo/ritmo-e-corte.md`, `tests/test_jarvis_aviso_main_verde.py`, `changelog.d/v049-dir27-aviso-main-verde.md`), um commit só.

## Achados
- A1 (recomendado) agents/jarvis.md:37 · o Jarvis lê ritmo-e-corte.md antes de abrir item, encerrar tarefa ou juntar na develop; o momento do aviso (PR da main ficou verde) não está nessa lista, e o detalhe da linha 58 pode não estar à mão. Cartão: citar a leitura no passo da versão, quando houver folga no orçamento.

## Sondas

## Parecer
**Aprovado.** Faz o que a E1.2221 pede, nem mais: só a linha 58 de `skills/trabalho-em-paralelo/ritmo-e-corte.md` ganha o detalhe (checks verdes no head, número do PR, head curto, "verde, o merge é seu", uma vez por head, e não o mescla), mantendo `R-MAIN` e o início da linha; `agents/jarvis.md` fica intocado, como a decisão técnica da etapa manda. O texto fica coerente com as outras menções do aviso (`skills/fluxo-do-pedido/SKILL.md:45` e `skills/falar-com-o-dono/nao-trava.md:20`, que aponta para o detalhe). Sem nome de projeto, número de PR nem data na skill (`R-NEUTRO`).

- Tamanho: 0 linhas de código (a mudança é de texto de skill; o resto é teste e changelog), um comportamento só, dentro do H1.
- Guardas do diff: nenhuma (sem código de controle), então sem mutante declarado.
- Teste: 4 casos, um por ataque declarado (detalhe na linha, `R-MAIN` sem ordem de mesclar, uma vez por head, neutralidade com o mínimo de 10 termos). Lê o texto da skill, o que aqui é o próprio entregável (texto de processo), não substituto de teste de comportamento. A contagem exata de `mescl*` no ataque 2 é rígida de propósito: qualquer verbo de mesclar novo na linha reprova.
- Rodado à mão só o teste novo: `Ran 4 tests in 0.002s OK`.
- Fragmento `changelog.d/v049-dir27-aviso-main-verde.md` presente.
- CI do head (run 49411897837): suíte 10/10, instalação, verificações longas, mutação, catraca (conferência) e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: f8c8fdde6ec2ff782804013edd62e26a5ef98452 verde
