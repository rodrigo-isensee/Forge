---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-ambiente-caminhos-do-isolamento
commit: a820234934a82038f06c94162cda3800dc47f188
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, defeito AMBIENTE-CAMINHOS-DO-ISOLAMENTO, volta 2 (E14.1438)

Revalidação só do delta (H3). Delta lido: `forge-check parecer delta docs/reviews/v048-ambiente-caminhos-do-isolamento.md`, intervalo `70fd6881..75759fde`: "delta: nenhum arquivo do domínio mudou", com `tests/test_preparar_estacao.py` dispensado como teste do QA aprovado. Conferido à mão o diff de código `70fd6881..a8202349`: só `tests/test_preparar_estacao.py` (+9, `test_destino_existente_fora_do_home_nao_e_apertado`); `scripts/` sem mudança.

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:501 · a guarda `dentro_do_home` do go-rwx agora tem teste do ramo de falha, mas não tem mutante declarado em `tests/mutantes/`; declare-o num `v048-ambiente-caminhos-do-isolamento-2.json` (a spec atual já passa de 8).

## Sondas

## Parecer
Aprovado. O teste novo cobre o ramo que faltava (destino existente fora do home, modo 0755, segue 0755 depois do `--container`), é de comportamento, não lê a fonte, e roda isolado em pasta temporária.
- Teste novo: `python3 -m unittest tests.test_preparar_estacao.CaminhosDoIsolamento.test_destino_existente_fora_do_home_nao_e_apertado`: 1 teste, OK.
- Mutante à mão na cópia de revisão, `scripts/preparar-estacao.sh:501` `if dentro_do_home "$alvo"; then` trocado por `if true; then`: `FAILED (failures=1)`, morreu; fonte restaurada (`git status` limpo).
- Os recomendados A1 a A3 da volta 1 seguem como cartões depois do merge; nada novo afrouxa.
- ci: a820234934a82038f06c94162cda3800dc47f188 verde via 75759fdef0f8c926609c94f2d80e1070ceb4d498
- run do CI: 46940018286, `completed success` no `75759fde`, descendente que só toca `docs/qa/` (o run do `a8202349` foi substituído pelo envio do parecer do QA); as dez partes da suíte, instalação e `catraca (conferência)` verdes.

Commits: `a8202349` é um `test(ambiente)` coerente, em português, com o motivo na mensagem.
