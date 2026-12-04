---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c4-corpo-conferido
commit: 3db593d4dfb73a69675c326f1a2a7ded9ddc61e7
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049

## Achados
- A1 (bloqueante) bin/forge-check:2371 · publicado_no_pr decide com ler_frontmatter e descarta os erros. O M8.1 conferiu outro parser (frontmatter() de forge_pareceres): `parecer:aprovado` sem espaço depois de `parecer: reprovado` vira aprovado (S1). Sobreponha o (parecer, commit) conferido ou recuse com erro.
- A2 (recomendado) bin/forge-check:821 · Q3 e Q4 da spec v0434-integracao (linhas 821 e 995, `desatualiza`) sobrevivem no head e já sobreviviam na base 4193061f; o diff não toca essas linhas. Vira cartão: teste do ramo de falha das duas guardas do `sobreposicao`.

## Sondas
- S1 · python3 -I: texto `---\ntipo: review\nparecer: reprovado\nparecer:aprovado\n---\n` em forge_pareceres.frontmatter e em forge-check ler_frontmatter · espera: o mesmo `parecer` nos dois · obtido: `reprovado aprovado`

## Parecer
Reprovado por A1. É o mesmo defeito do A1 do parecer de segurança (S1 e S2 de lá), que eu tinha deixado passar na leitura. Reproduzi a divergência dos dois parsers (S1 aqui). Ela fere a "fonte única" que este corte promete: o M8.1 confere um texto, e a decisão do `pr` lê outro. Na base, `publicado_no_pr` usava só os valores conferidos (`{"parecer": veredito, "commit": origem}`).

Correção (do autor, E1.139):
- em `bin/forge-check:2371`, `campos = (ler_frontmatter(texto)[0] or {}) | {"parecer": veredito, "commit": origem}`, ou recuse o status quando `ler_frontmatter` der erro;
- um teste de regressão em `PrPeloStatus` com a chave repetida sem espaço;
- um mutante que tire a sobreposição.
Na volta, leio só o delta.

O resto do diff está correto.

Fonte única. `pendencias_do_texto` (bin/forge-check:2336) junta o critério (PAR-P2), o aceite do QA, o G1.2, o `veredito_do_parecer` com os dispensados e o `suite_do_parecer`. O `cmd_pr` (2278) e o `publicado_no_pr` (2371) chamam a mesma função, sem cópia. O `rid` do `suite_do_parecer` sai de `PASTA_E_REGRA[tipo][1]`, que é o mesmo valor. O `de_trabalho=True` fixo no status está certo, porque `publicados` só existe com `de_trabalho` (2244).

Corpo do sha256 conferido. `conferido` (bin/forge_pareceres.py:191) devolve o `body` só depois do registro (M4.1), da conta, do `html_url` e do sha256 (M5.1). Em toda recusa o corpo é None, e o `target_url` nunca é seguido. A `rodada_anterior` (306) usa o mesmo `conferido`, pula a origem do vigente e o que não confere, e só roda com o vigente válido. Os leitores da tupla de `vigentes` são `bin/forge-vigia:79`, que lê só o `v[0]`, e o `linha_parecer`, agora com `[:4]`.

Medida do corpus. Ela sobe 6725582 → 6725773 (+191, +0,003%), com os subprocessos iguais e a prova em `tests/provas/v0479-corpus-custo.md`. É decisão do time, dentro da alçada de +0,5%, e a parte 3/10 do CI do head passa com o valor novo.

Mutantes da spec do item: os 11 morreram no head. C4-M6 morreu por erro do teste declarado. Toda guarda mudada está coberta (`--cobertura`), e os trechos das specs realinhadas estão no lugar (`--conferir`).

Sobreviventes Q3 e Q4 da v0434-integracao (decisão pedida no brief): vão a cartão e não seguram este PR. O porquê:
1. As linhas 821 e 995 ficam fora do diff, cujos trechos começam em 2253.
2. Já sobreviviam na base.
3. Dessa spec, o PR só realinhou o Q13, que está no lugar.
Pelo `R-REVIEW`, bloqueia só defeito provado no que o item muda, e o item não criou nem afrouxou essas guardas.

- ci: 3db593d4dfb73a69675c326f1a2a7ded9ddc61e7 verde
