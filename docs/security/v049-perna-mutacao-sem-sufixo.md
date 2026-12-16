---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-perna-mutacao-sem-sufixo
commit: d3810c1a4cabe7426a68cbb52d0eae2d51a97c54
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 E1.2315 (PR 1509, head d3810c1a)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-check, `checks_ruins`: prova do CI na entrega e portão de merge)

## Resumo
Diff lido (dd7ed1f3..d3810c1a): `bin/forge-check:1812-1814`, `tests/test_forge_pronto.py:473-487`, a spec `tests/mutantes/v049-perna-mutacao-sem-sufixo.json` e o fragmento do changelog.

A mudança só alarga o casamento do par de família (o único é `CI/mutação (specs do diff) (*)`, `JOBS_DO_AGREGADOR`): o check de nome igual à base passa a contar como perna, como o GitHub nomeia a perna de spec vazia (confirmado no PR 1507: `mutação (specs do diff)`, workflow `CI`, pass). Não abre aceite indevido:
- outro workflow ou status de commit (workflow vazio) com o mesmo nome não casa: o filtro `wf in ("*", workflow)` segue na mesma expressão (1814), e o par traz `CI`;
- homônimo de nome parecido (`<base>x`, `<base>(x)`, `<base> extra`, `<base> ` com espaço final) não casa: igualdade exata ou prefixo `<base> (`;
- perna vermelha não é coberta por uma homônima verde: `any(bucket != "pass")` sobre todas as casadas (1815), e a perna sem sufixo em `skipping` ou pendente também barra (critério mais estrito que o dos lidos);
- par sem ` (*)` fica como estava (`base is None` zera a perna).
O caminho restante, um workflow do próprio PR chamado `CI` com um job de nome forjado, é anterior a esta mudança (o prefixo `<base> (` já o permitia) e exige editar o CI no diff, que passa pelos portões.

## Sondas

## Riscos aceitos e ferramentas
Sem risco aceito. Rodei `tests.test_forge_pronto.ProvaDoCi` (13 OK) e `forge-mutante` da spec do PR: os 5 mutantes morreram (1813 e 1814). Sondas à mão sobre `checks_ruins` com `gh_json` e `checks_exigidos` trocados no processo: base verde mais perna com sufixo em fail reprova (fora de pass); base verde com workflow vazio ou `Catraca` reprova (ausente); base em `skipping` reprova; base verde no `CI` sozinha passa; base com espaço final reprova (ausente). Ferramentas de varredura não se aplicam (sem dependência, workflow ou segredo no diff).

CI do head d3810c1a: as 10 partes da suíte, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, instalação, teto de pulados, `mutação (lista das specs)`, a perna da spec deste PR e `catraca (conferência)` em pass; `bateria (espera parecer)` e `catraca (espera rótulo)` aguardam parecer e rótulo; a `catraca` em fail é a rodada 49526798807, superada no mesmo head pela 49527595040 (success).

- ci: d3810c1a4cabe7426a68cbb52d0eae2d51a97c54 verde
