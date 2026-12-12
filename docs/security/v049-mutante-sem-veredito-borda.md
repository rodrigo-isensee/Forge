---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-sem-veredito-borda
commit: 57725de7bee9a4952e5a89e5d9f5b4e38eccb1d3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049-mutante-sem-veredito-borda

PR 1414 (E1.1604, cartão MUTANTE-SEM-VEREDITO-EM-CASOS-DE-BORDA), etapa E1.1629. Diff revisado: `711643cd...57725de7` (bin/forge-mutante, tests/test_forge_mutante.py, tests/mutantes/v049-mutante-sem-veredito-borda.json, changelog.d). O head remoto 94dc393c só soma o parecer do review (docs/reviews/), sem código. Primeira rodada: não havia parecer anterior (o `forge-check parecer delta` não achou o arquivo).

- ci: 57725de7bee9a4952e5a89e5d9f5b4e38eccb1d3 verde

## Gatilhos
Gatilhos: controles do Forge (o `forge-mutante` é a ferramenta de prova cujo log o `forge-check entrega --mutantes` lê).

## Detalhe dos achados
Sem achado. O que se conferiu, com a sonda de cada ataque do brief (todas em pasta temporária de teste, no repositório de brinquedo da classe `Execucao`, nunca no repositório medido):

- **SIGINT no meio da mutação; o arquivo volta?** A mutação nunca toca o repositório: cada mutante roda numa cópia em `trabalho` (bin/forge-mutante:1460-1461), apagada no `finally` (bin/forge-mutante:1587-1590) depois de o `with` do pool esperar as threads. Sonda S1 (SIGINT com o teste do mutante no ar): rc=130, última linha do log `rc=130`, sem traceback, `git status --porcelain` vazio, `lib.py` igual ao commit, nada sobrando em `$TMPDIR`. Não explorável.
- **O log fecha com `rc=130`, nunca verde?** O `com_log` grava o `code` do `SystemExit` (bin/forge-mutante:1416-1420); o `forge-check` só aceita a última linha igual a `rc=0` (bin/forge-check:4357). Mutante extra numa cópia (`SystemExit(128 + signal.SIGINT)` trocado por `SystemExit(0)`): o teste declarado falha (`0 != 130`). Não explorável.
- **KeyboardInterrupt fora do ramo convertido** (antes do `try` de bin/forge-mutante:1557 ou depois dele). Sonda S5 (o `com_log` com uma rodada que lança `KeyboardInterrupt`): a exceção propaga e o log fecha com `rc=2`, a falha de antes. Sonda S3 (SIGINT 0,15 s depois da partida): rc=130, log `rc=130`, árvore limpa. Falha fechada nos dois. Não explorável.
- **SIGINT duplo.** Sonda S2 (dois `kill -INT` seguidos): rc=130, log `rc=130`, sem traceback, árvore limpa. Se o segundo cair dentro do tratador (bin/forge-mutante:1564-1575), sai um `KeyboardInterrupt` cru e o log fecha com `rc=2` (S5): ainda falha. Não explorável.
- **rc 130 sem o sinal.** O `KeyboardInterrupt` só nasce do SIGINT no processo principal; o código do mutante e os testes rodam no subprocesso `--executar` (bin/forge-mutante:324-327), que não injeta exceção no pai. Sonda S4 (rodada sem sinal): rc=0, log `rc=0`. E 130 é recusa, nunca aprovação. Não explorável.
- **Nada que hoje recusa passa.** `raise erro` relança o mesmo objeto nos outros casos (bin/forge-mutante:1575). Assim, `ArvoreMudou`, `RuntimeError` e `OSError` seguem nas mesmas cláusulas, que dão 2 (bin/forge-mutante:1576-1586). Os trechos `de` do M1 e do M2 aparecem uma vez cada no arquivo (AR-12 conferido).

Teste de abuso rodado: `python3 -m unittest tests.test_forge_mutante.Execucao.test_sinal_no_segundo_plano_sai_sem_veredito_com_motivo_e_fecha_o_log` OK (1 teste). A suíte inteira vale pelo CI do head (acima).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e sondas locais com a biblioteca padrão. As de segredo e de workflow não se aplicam, porque o diff não toca segredo nem `.github/`.
