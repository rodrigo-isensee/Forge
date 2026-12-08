---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-limpeza-jarvis-forge
commit: ecd325480e2736396b7d9ea7ef80f44600351d17
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1010, PR 1329, cartão LIMPEZA-CLONES-VELHOS, PR-9), volta 1

Revalidação (H3, R-REVIEW) do parecer reprovado no head 119ed2be. Li só o delta 119ed2be..ecd32548 que `forge-check parecer delta` aponta no domínio: `scripts/jarvis-forge`, `tests/test_jarvis_forge_limpeza.py` e as specs de mutante (`v049-limpeza-9*.json` saíram, `v049-limpeza-jarvis-forge.json` e `-2.json` entraram).

- ci: ecd325480e2736396b7d9ea7ef80f44600351d17 verde
- checks do sha revisado: todos concluídos e verdes, `instalação (python 3.14)` incluso, fora `catraca` e `catraca (conferência)`, que esperam o parecer.
- testes afetados (1 processo): `python3 -m unittest tests.test_jarvis_forge_limpeza` deu 13 testes OK.
- mutantes: `bin/forge-mutante --processos 1` com as duas specs numa rodada só (rc 0): os 15 declarados morreram. `--cobertura --base cb5bf17b`: todas as guardas do diff cobertas, nenhuma linha descoberta.
- shellcheck `scripts/jarvis-forge`: limpo.

## Parecer
Aprovado no head ecd32548.

- A1 (bloqueante), resolvido. A reentrada no tmux (linha 353) passa `FORGE_LIMPEZA` e `FORGE_LIMPEZA_TETO` pelo `env`, já validados nas linhas 49 a 56. O teste `test_dentro_do_tmux_o_opt_out_e_o_teto_chegam_a_sessao` confere o opt-out (nenhuma chamada da ferramenta) e o teto de 1 s. Os dois mutantes da linha 353 (em `tests/mutantes/v049-limpeza-jarvis-forge-2.json`) morrem.
- A2 (recomendado), resolvido. O tmux falso roda o comando sob `env -i`. Do cliente passam só PATH, HOME, os registros e os STUB_*. FORGE_* chega só pelo `env` do comando, como no tmux real (checklist 12).
- A3 (recomendado), resolvido. A ferramenta roda com `timeout ... python3 -I` (linha 127). A falsa, em Python, grava `sys.flags.isolated`, e o teste com um `sitecustomize` injetado no PYTHONPATH prova o isolamento; o mutante que tira o `-I` da linha 127 morre. Conferi que a `forge-copia` real roda sob `-I`: o Python 3.14 tira a pasta do script do sys.path, mas ela a insere à mão na linha 77 (`python3 -I bin/forge-copia --help` deu rc 0).
- Troca do nome das specs (fora do brief declarado, conferida no delta): o `pedido` antigo, `v049-limpeza-9`, era lido como outro pedido, e o `forge-mutante` recusava as duas specs juntas (QA A1). Com o nome novo, rodam juntas. Cada `de` aparece uma vez só no script, e não sobrou referência viva ao nome antigo: ele aparece só nos pareceres anteriores, como histórico.
- Os mutantes novos de `tests/mutantes/v049-limpeza-jarvis-forge-2.json` cobrem também o padrão `limpar=0` e a opção `--limpar` (linhas 21 e 27), que na volta anterior não tinham mutante.

Ordem do merge, sem mudança: o PR fica em rascunho até a PR-5 e a 0.49.3 estarem na main (E1.1002). Continua o conflito de uma linha com o PR 1327 em `bin/forge-testes`. A resolução é a união. Quem entrar por último resolve, e o `forge-check pr` aponta quem revalida.
