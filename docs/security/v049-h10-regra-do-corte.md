---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-h10-regra-do-corte
commit: c6e1e310c3b4aa8fff8589f21a1f4c87c6b963a0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049-h10-regra-do-corte (E1.1590, PR 1400, H10 PR-1)

Escopo: diff de `34899e71` (base `develop`) a `c6e1e310`: `skills/trabalho-em-paralelo/ritmo-e-corte.md` (+7), `tests/config.json` (+5 invariantes, 1 linha trocada só pela vírgula) e o fragmento `changelog.d/v049-h10-regra-do-corte.md`. O head do PR (`df75356f`) só acrescenta o parecer de review sobre `c6e1e310`.

Gatilhos: controles do Forge (`tests/config.json`)

## Parecer
Aprovado.

- Invariante só acrescenta: comparação estrutural de `tests/config.json` entre `34899e71` e `c6e1e310` (todas as chaves e itens de lista), 0 itens removidos e 5 novos, todos em `invariantes` de `skills/trabalho-em-paralelo/ritmo-e-corte.md`; os 5 trechos, lidos como regex, casam no texto do head.
- Nada sai de `docs/regras/` nem de outro controle (`hooks/conformidade.json`, `tests/catraca.py`): o diff só toca os 3 arquivos acima.
- Texto novo sem brecha: `ritmo-e-corte.md:24` cita o forge-fechar com `--lote` fora de crase como descrição, não comando pronto; o `bin/forge-fechar` que ele nomeia aceita só 2 ou 3 itens, recusa branch `main`/`develop`/`homolog` como item e nunca mescla na `main`, usa `--force`/`--no-verify` nem dispensa parecer ou check (cabeçalho e validação do `--lote`). O "até 3 por lote" bate com esse limite. Nada no texto manda pular portão, hook ou sandbox (`R-MAIN`, `R-VERIFY`): `:23` exige portões próprios por parte e a suíte verde sozinha.
- `:22` (base comum "desligada", "sem chamador ou atrás de flag") não autoriza desligar controle existente: fala do que é novo e compartilhado, que segue como parte com portões próprios; invariante na base comum continua gatilho de `R-SEGURANCA`.
- Ferramentas: só leitura do diff e comparação local; sem varredura de segredos necessária (nenhum arquivo de configuração ou credencial tocado).
- CI: run 48765437634 no `c6e1e310` concluído com sucesso; no head `df75356f` (mesma árvore de código), todos os checks verdes, fora `bateria (espera parecer)`, pendente à espera deste parecer.
- ci: c6e1e310c3b4aa8fff8589f21a1f4c87c6b963a0 verde
