---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ci-diario-verde
commit: 0db9e675d27e723499e352cd03266b41075fcb3c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (PR 1593, CI diário em 4 partes por peso, E1.2853)

1ª rodada, head 0db9e675, três commits sobre a base 573b5309 (merge-base igual à base do brief). Diff inteiro contra a develop lido: 7 arquivos, o job `mutantes` de `.github/workflows/diario.yml`, as specs `tests/mutantes/v049-diario-mutantes-matriz.json` e `tests/mutantes/v0481-f6-ci-uma-vez.json`, três testes e o fragmento de changelog. CI do head (run 50380565090, headSha 0db9e675, success): suíte 1 a 10, instalação, mutação das duas specs do diff, bateria, catraca e teto de pulados verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

- ci: 0db9e675d27e723499e352cd03266b41075fcb3c verde

Afrouxamento real: não. Permissões, segredos, teto de tempo e validação da entrada ficam iguais ou mais estritos; a divisão muda de índice para peso sem tirar spec da fatia.

## Gatilhos
Gatilhos: workflow de CI (`.github/workflows/diario.yml`), spec de mutantes de um controle do CI

## Achados

## Sondas

## Detalhe dos achados
**Permissões e segredos.** Nada muda: `permissions: contents: read` no topo (`.github/workflows/diario.yml:13`), o job `mutantes` não sobrepõe (herda só leitura), o checkout segue com `persist-credentials: false` (`:101`) e `ref: develop`; o único job com escrita segue o `cartao` (`:167`, só issues), intocado. Nenhum segredo novo, nenhuma ação nova nem pino trocado.

**Teto de tempo.** `timeout-minutes: 60` por parte (`:91`) e o prazo de 900 s por spec (`:154`) ficam. O teto do dia passa de 3 para 4 partes de 60 min (no máximo 240 min de runner por dia em vez de 180), compensado por cargas menores por parte.

**Custo (R-CUSTO).** O repositório é público (lido por `gh repo view`): runner hospedado padrão sem cobrança; um job a mais por dia, gatilho só `schedule` e `workflow_dispatch` (`:8-11`), `concurrency` sem cancelamento mantido. Sem custo novo.

**Entrada e divisão.** `PARTE` vem da matriz literal e segue recusada fora de 1 a 4 antes do `int()` (`:125`); sonda local na árvore do head com `PARTE='4;id'` saiu rc 1 com a mensagem e stdout vazio, e as partes 1 a 4 de hoje deram 15, 16, 16 e 16 specs. A partição gulosa (`:136-140`) é determinística (ordem por peso e nome), atribui cada spec a exatamente uma parte e a parte vazia num dia de 3 specs não tira nada da fatia (união e disjunção provadas pelo `test_partes_disjuntas_cobrem_a_fatia_do_dia_de_30_dias`, equilíbrio pelo `test_pesos_desiguais_nao_juntam_as_specs_pesadas_numa_parte`; os 12 testes dos dois módulos do diário verdes localmente). As guardas do job (recusa da PARTE, disjunção, peso somado, `fail-fast: false`, teto de 60 min, `--ids` só com pendente) seguem com mutante na spec da matriz e na do F6, ambas verdes na perna de mutação do CI.

**Observado, sem achado.** A linha passada ao `bin/forge-mutante` segue sem aspas (`:154`, já assim na develop); os nomes e ids vêm só de arquivos da develop revisada, sem caminho externo de entrada. Cada parte faz o próprio checkout da develop: se a develop avançar entre o início das partes, as divisões podem divergir por um dia (já ocorria com a divisão por índice); é robustez da cobertura, sem caminho de ataque.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do workflow no head, sonda do passo extraído na árvore do head, os dois módulos de teste do diário e o CI do head; a suíte inteira vale pelo CI. Faltam no PATH gitleaks, zizmor, actionlint, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem ação nova.
