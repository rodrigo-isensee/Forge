---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-erros-jarvis-texto-livre
commit: 53e0cbeb7293116ae1946e66471ee650327fff09
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (ERROS-HISTORICO-LIDO-COMO-ERRO, PR 1348)

Etapa E1.1097, brief v049-tech-lead-613, head 53e0cbeb, base 9fb03eb3. Primeira rodada.

- ci: 53e0cbeb7293116ae1946e66471ee650327fff09 verde

## Parecer
Aprovado. Faz o que o cartão pede: uma alternativa nova na `MARCA_DE_ERRO` (`bin/forge_erros.py:26-27`), `(?<![-\w'"])ERRO-[A-Z]+: `, aplicada depois do `CITADO.sub`, então a marca entre crases continua fora. Comentário do contrato atualizado junto; fragmento em `changelog.d/`.

Pontos que o brief mandou conferir:
- **Falso positivo nos pedidos reais:** comparei a regex antiga e a nova sobre a pasta de controle (`/root/.forge-contrib`): 336 chaves antes, 344 depois, nenhuma sai. As 8 novas são anotações de erro de verdade: `versao-037/038/041@2026-11-07 15:05` (a mesma linha `(volta da branch única) ERRO-JARVIS: ...`, com `Prevenção:`), `v0456@2026-11-12 08:44`, `v046@2026-11-12 14:44` (v046.md:649), `v047@2026-11-13 13:08`, `v047@2026-11-16 05:57` e `v047@2026-11-16 22:54`. Nenhuma é narração que só cita a marca.
- **Retro de versão fechada passa a acusar falta?** Não: `falta_na_retro` dá o mesmo resultado com as duas regexes nas 9 versões com retro (0.48.6 a 0.49.4), e a `linha_do_pr_main` de 0.49.3 e 0.49.4 sai idêntica. As 8 chaves novas são de novembro, anteriores às janelas.
- **Afrouxa regra?** Não: a mudança só amplia o que conta como erro; nenhuma chave sai e nenhum motivo de recusa some.

Testes e mutantes (nesta cópia, `FORGE_SUITE_PROCS=1`): os dois testes novos, um por vez, OK; `tests.test_forge_erros` OK; `bin/forge-mutante` sobre `tests/mutantes/v049-erros-jarvis-texto-livre.json` em 53e0cbeb7293: os 3 mutantes declarados morreram (`bin/forge_erros.py:27`: a alternativa anulada, a guarda de hífen, letra ou aspa colada antes removida e o `: ` final removido). A guarda mudada é uma linha (a alternativa), com teste do ramo que conta e do que não conta.
