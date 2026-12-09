---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-release-abre-pedido-corte
commit: d56552fbb000b8a587d23458f07a7891b743de89
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049, E1.1162 (PR 1360, RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA fatia 2)

Diff 572c8ee3..d56552fb: `bin/forge-fechar` (+18), `tests/test_fechar_corte_pedido.py`, `tests/mutantes/v049-release-abre-pedido-corte.json`, `changelog.d/v049-release-abre-pedido-corte.md`. Classe C (sensível da catraca: `bin/forge-fechar`).

## Achados
- A1 (recomendado) bin/forge-fechar:2043 · rc 1 vira "já existia", mas exceção não tratada no abrir-pedido-release.py (iterdir sem permissão, erro na escrita após O_EXCL) também sai 1 em Python: o corte diria "já existia" sem pedido. Sugestão: o script reservar um código próprio para "já existe" ou capturar OSError como 2.
- A2 (recomendado) bin/forge-fechar:121 · o cabeçalho e o die da linha 273 dizem que o --corte aceita só --base, --espera, --espera-ci e --dry-run, mas agora o --quadro decide a pasta do pedido (e já era aceito em silêncio). Sugestão: citar o --quadro nos dois textos e repassá-lo no --laco (risco já listado no PR).

## Conferência
- Escopo: faz o que o cartão pede (fatia 2): abre o pedido ao abrir o PR da marca, no ramo já no origin e só diz `rodaria` no `--dry-run`; falha do script é aviso, sem `die`, e a marca fica. Nada além.
- Leitura das guardas: as 6 linhas de guarda novas (o `seco` na função, o `|| rc=$?`, os ramos `1)` e `*)`, o `"$r" != erro` e o `seco` antes do `rodaria`) têm um mutante cada em `tests/mutantes/v049-release-abre-pedido-corte.json` e teste de comportamento do ramo de falha (script com saída 2 e script ausente). Os trechos ancorados por `v0481-corte-completo` e `v0480-d4-corte-contador-3` ficaram sem mudança (AR-12 conferido).
- `python3 -I` no script que decide (AR-5 conferido); o teste roda o script de verdade e reaproveita o ambiente limpo de `test_fechar` (AR-4).
- Ordem: o pedido abre depois do `criar_pr`; se o PR falha, o `die` para antes e a volta seguinte cai no ramo "já no origin", que abre o pedido. Sem pedido duplicado: o script grava com `O_EXCL`.
- Tamanho: 18 linhas de código, dentro do teto (H1). Commit único, Conventional Commits em português, fragmento em `changelog.d/`.
- Achados recorrentes (PA-7): conferidos AR-4, AR-5, AR-6, AR-12; nenhum se repete aqui.

## Verificação
- ci: d56552fbb000b8a587d23458f07a7891b743de89 verde
- leitura do CI (gh pr checks 1360): todos `pass` fora `bateria (espera parecer)`, pendente pelo parecer; `bateria (pareceres)` e `catraca` também `pass`.
- teste novo: `python3 -m unittest tests.test_fechar_corte_pedido` · Ran 6 tests, OK.
- mutante: `python3 bin/forge-mutante tests/mutantes/v049-release-abre-pedido-corte.json` recusado pela carga (rc 2, "load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado"); não rodei à mão. Vale o rodado do autor no PR (M1 a M6 mortos, `--cobertura --base 572c8ee3e` rc 0); li cada mutante contra o teste citado e cada um derruba uma asserção dele.
- sonda (A1, não reproduzida): pasta com modo 300 como root lista mesmo assim (o script saiu 2); o achado fica por leitura, por isso recomendado.

## Parecer
Aprovado. A mudança é pequena, isolada numa função, falha fechada para o corte (só aviso) e coberta por teste de cada ramo e mutante por guarda. A1 e A2 são recomendados: viram cartão depois do merge.
