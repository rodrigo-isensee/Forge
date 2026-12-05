---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-contador-quadro-vazio
commit: 78cf2331a8029095198e7aa21e93bffbc608e1be
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.294, PR 1196, recibo com quadro sem cartões)

Instância diferente do autor (entrega E1.287). Review em paralelo com QA e segurança no mesmo head.

## Escopo lido
- Diff `b37f63f1..78cf2331`, dois commits (Conventional Commits em português): `hooks/recibo.py` (+11/-4), `tests/test_hook_recibo.py` (+18), `tests/mutantes/v049-contador-quadro-vazio.json` (três mutantes), `changelog.d/v049-contador-quadro-vazio.md`. Código de produção dentro do teto H1, um comportamento só.
- Guardas mudadas: `hooks/recibo.py:83` (`int(abertos) == 0`), `:103` (`endswith(SEM_CARTOES) and LINHA.fullmatch`), `:104` (`startswith` do prefixo do contador); um mutante por linha.

## Checklist
1. Pedido: com a última saída do contador em `backlog: 0 abertos`, o hook aceita qualquer P inteiro na linha da fala; versão e N de T seguem os do contador, e a forma da linha segue exigida. Nem mais, nem menos. O formato `0 abertos (nenhum)` do teste é o que `bin/forge-contador:206-207` imprime com quadro vazio.
2. Regras: fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados; `R-NEUTRO` ok; docstring do hook atualizada (item 2).
3. Legível: `SEM_CARTOES` nomeia o caso e vira a mensagem da volta (`para fazer: P (o quadro lido não tem cartões)`), que diz ao Jarvis o que falta sem impor número.
4. Bordas: o prefixo comparado termina em ` · para fazer: `, então `7 de 200` ou outra versão não passam; `para fazer: x` cai no `LINHA.fullmatch`; quadro bom seguido de vazio vale o último (teste 3).
7. Testes: três novos, de comportamento (subprocesso do hook), cobrindo aceitação (0 e 59), recusa de N de T errado, de P não numérico e de fala sem linha, e a ordem das saídas.
11/12. Sem teste de ausência nem falso de `git`/`gh` novo.

## Verificações
- `python3 -m unittest tests.test_hook_recibo`: `Ran 39 tests`, `OK`.
- Mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v049-contador-quadro-vazio.json` → os três mortos: `hooks/recibo.py:83` (o zero de abertos), `:103` (a forma da linha) e `:104` (versão e N de T do contador).
- ci: 78cf2331a8029095198e7aa21e93bffbc608e1be verde
- `gh pr checks 1196` no run 47422091882 (`headSha` 78cf2331 conferido): suíte 10/10, instalação, verificações longas, teto de pulados, catraca (conferência) verdes; pendente só `bateria (espera parecer)`, que aguarda os pareceres.

## Achados
- A1 (recomendado) hooks/recibo.py:108 · a linha recalcula `final.strip().split("\n", 1)[0].strip()`, já guardado em `primeira` na linha 102; usar `primeira` evita a duplicação.

## Parecer
Aprovado. A exceção vale só para quadro sem cartões, mantém versão, N de T e forma da linha impostos, e cada guarda nova tem teste do ramo de falha e mutante morto. A1 é só legibilidade e vira cartão depois do merge.
