---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-selo-ej34-sonda
commit: 15c276c77bf437cd9fb1fee09a5af54a5be4215e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1017, família do selo, volta 1, E14.425)

Revalidação por delta do parecer reprovado em 38ce9041 (E14.416, ele fica no git). Revisor: security-engineer, não o autor.

- ci: 15c276c77bf437cd9fb1fee09a5af54a5be4215e verde (run 46279100604: as cinco partes da suíte, passos, verificações longas, python 3.14, instalação, teto de pulados e árvore provada verdes; só `bateria (pareceres)` e o agregado `bateria`, que falha só por ele, esperam este parecer)

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`, conferência do `brief selar`), herdado da 1ª rodada.

## Revalidação por delta
`forge-check parecer delta` no intervalo `38ce9041..15c276c7`: nenhum arquivo do domínio mudou; fora do domínio, `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md`. `bin/forge-check`, hooks, `.githooks/` e `.github/` sem mudança no intervalo (`git diff --stat`); o resto são os três pareceres da 1ª rodada.

Delta lido por inteiro:
- `tests/apoio_volta_unica.py:239-243`: só a constante `MEDIDA_DO_CORPUS["interpretador"]` sobe de 6092831 para 6094490 (+1659), com a linha de histórico SELO-EJ34-SONDA; `RUIDO_DO_CORPUS` segue 0, subprocessos e o teto deles (4631) sem mudança. A catraca de custo continua determinística e fechada.
- `tests/provas/v0479-corpus-custo.md` (seção SELO-EJ34-SONDA): +1659 é exatamente o que a 1ª rodada mediu entre a base 87b03dc7 e a lógica do 38ce9041; somado ao nível a mais do tmp no CI (+460), dá 6094950, o valor do CI na parte 4/5 do 38ce9041. Total 24011/5897219 = 0,407%, abaixo de 0,5% (decisão do time, registrada).

Conclusão: o custo novo é só o da exceção aprovada no mérito; nenhuma lógica mudou desde a 1ª rodada, então a análise do controle (porta única de `sondas_conferidas`, igualdade exata, falha fechada) segue válida sem releitura.

Achados anteriores:
- A1 (bloqueante, CI vermelho no corpus): fechado. Medida remedida com prova em `tests/provas/`, como a correção mínima pedia; `test_corpus_nos_dois_hooks` passa no CI do head (parte 4/5 verde).

O A2 recomendado do review (tech-lead) virou cartão; não é deste domínio.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`, leitura do diff e o CI do head; a suíte inteira roda no CI.
