---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ready-espera-catraca
commit: 7fcee75af551c0f70dc4616b8b1077c03a821fc4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.360, PR 1207, classe C), rodada 1

Cartão FECHAR-READY-ANTES-DA-CATRACA (E1.347). Diff `32df55bf..7fcee75a` (dois commits): `bin/forge-fechar` (+34 -1: `catraca_do_head`, `esperar_catraca_do_pronto` e o bloco do rascunho no passo 6), `tests/test_fechar_ready_espera_catraca.py` (novo, 6 testes), `tests/test_fechar.py` (gh falso: catraca nova verde depois do pronto), `tests/test_fechar_rascunho.py` (entre o pronto e o merge, só leituras de check-runs), `tests/mutantes/v049-fechar-ready-espera-catraca.json` (M1 a M7), âncoras realinhadas em `tests/mutantes/lote-unico-032-l02.json` (M3) e `tests/mutantes/v048-fechar-rele-pr.json` (RP1, RP2), `changelog.d/v049-fechar-ready-espera-catraca.md`.

## Conferência
- ci: 7fcee75af551c0f70dc4616b8b1077c03a821fc4 verde
- checks lidos: `gh pr checks 1207` no head 7fcee75a: suíte 1..10/10, bateria (passos, verificações longas, python 3.14), instalação, catraca e catraca (conferência) do run 47484420827, árvore já provada, teto de pulados em pass; pendente só `bateria (espera parecer)` (rc 8)
- pedido: o passo 6 lê o id da catraca antes do `gh pr ready` (`catraca_do_head 0`), e depois dele espera a execução de id maior em `completed/success` (`esperar_catraca_do_pronto`); para sem merge com a catraca nova terminada fora de success (:1296), prazo esgotado (:1299), leitura que falha (:1282) ou o PR já MERGED na releitura (`mesclado_por`, :2450). O PR que não é rascunho não muda (teste `test_pr_ja_pronto_nao_espera_catraca_nova`). Faz o que o cartão pede, nada a mais.
- gatilho real: `.github/workflows/catraca.yml:8` dispara em `ready_for_review` e a concorrência tem `cancel-in-progress: false` (:23), então a rodada do pronto nasce e não é cancelada; o `ci.yml` não reage ao pronto (:26), e `bateria` não precisa de espera nova. Ids de check-run crescem; o `> a` e o máximo por id no awk (:1283) escolhem a execução certa.
- fail-closed: a leitura antes do pronto que falha para com o PR ainda em rascunho; a depois dele para com o PR pronto e sem merge, mensagem diz para rodar de novo. `--espera` padrão 1800 s, contado do pronto (o total pode chegar a duas vezes o `--espera`; ver A1).
- guardas do diff, um mutante por linha (`--cobertura` não analisa shell, sai `não coberto: bin/forge-fechar`; conferidas por leitura): :1282 M4, :1283 M5, :1296 M6, :1299 M7, :2446 M1, :2449 M2, :2450 M3. `bin/forge-mutante --processos 1 tests/mutantes/v049-fechar-ready-espera-catraca.json`: M1 a M7 `morreu` (M1 por erro do teste, que passa sem o mutante). `--conferir --base 32df55bf`: "o trecho de cada spec do diff está no lugar" (RP1, RP2 e o M3 do lote realinhados).
- testes afetados no head: `tests.test_fechar_ready_espera_catraca`, `tests.test_fechar_rascunho`, `tests.test_forge_fechar.ReleituraAposReady`: 16 testes OK. Cada guarda tem teste do ramo de falha que afirma `merges() == []`, nenhum lê a fonte.
- gh falso (checklist 12): o awk do script casa o nome exato `catraca` (`$1 == "catraca"`); o falso do `test_fechar.py` só acrescenta a linha nova depois do `gh pr ready` registrado, não afrouxa a regra.
- `shellcheck bin/forge-fechar`: rc 0.
- tamanho: 34 linhas de código no item, um comportamento, dentro do H1. Fragmento do changelog presente.

## Achados
- A1 (recomendado) bin/forge-fechar:2033 · o plano do --dry-run do passo 6 e o cabeçalho (:12-14) não citam a espera da catraca do pronto nem que o --espera dela conta do pronto (total até 2x --espera); quem lê o plano não prevê a segunda espera.

## Parecer
Aprovado. A correção é a menor que fecha o defeito do PR 1203: lê o id da catraca antes do pronto, espera a execução nova verde e para sem merge em todo outro desfecho (terminada fora de success, prazo, leitura com falha), sem mexer no caminho do PR que já não é rascunho; o gatilho `ready_for_review` sem cancelamento confirma que a espera termina. Cada guarda mudada tem mutante que morre e teste do ramo de falha, as âncoras realinhadas estão no lugar e o CI do head está verde. O A1 é texto de ajuda e vira cartão depois do merge.
