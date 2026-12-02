---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-refila-por-tempo
commit: c21c693f04d0873c6a5cf272c1524d388e3cbdc4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1112, E14.1162)

Diff revisado: `223f4d83a7b2..c21c693f04d0` (5 commits; o `3418d66b` descendente é só o parecer do QA, em `docs/qa/`).

- ci: c21c693f04d0873c6a5cf272c1524d388e3cbdc4 verde

CI: run 46703959144 (CI) do `Revisar-sha` concluído com sucesso, as 10 partes da suíte, as baterias e a instalação verdes; Catraca 46703959135 e Espera 46703959107 verdes. Não rerrodei a suíte.

## Achados
- A1 (recomendado) hooks/agentes.py:683 · `parado` é o `Liberacao.status`, que dá None ao agente de outra sessão ou com escrita sob a trava `pesado`: o que acabou sem `SubagentStop` gravado vira `tempo` sem ter caído. Só registro, sem recusa; cartão para a leitura da fila (`forge-check fila`) tratar.
- A2 (recomendado) docs/propostas/v0479-bp3-sessao-duravel.md:73 · o §4.1 ainda diz que só a sessão morta entra em `interrompidos` e não lista o `motivo` nem o fechamento pelo `SubagentStop`; a fonte (docstrings) já mudou. Anotar a emenda M2-REFILA-POR-TEMPO na proposta.

## O que li
- `hooks/agentes.py`: `interrompido` ganha `motivo` (padrão `sessao`, o caminho antigo inalterado); `caidos_por_tempo` pega só id de agente, `desde` finito, fora do prazo, com `briefs` e sem notificação terminal; `caidos_da_sessao` (dentro do prazo) e `caidos_por_tempo` (fora) são disjuntos por `dentro_do_prazo`, sem item duplicado. O agente vencido sai de `agentes` na mesma gravação (`vigentes`), então entra uma vez só; o caminho que recusa antes da gravação não grava nada e recomputa na próxima. O `SubagentStop` fecha o item do mesmo id por `fechar_por_retomada`.
- Nenhum leitor de `interrompidos` recusa ou libera disparo (só o próprio hook grava; `forge-check fila` vem em outro item, `ideias.md`): a mudança só registra mais, não afrouxa trava.
- Tamanho (H1): cerca de 25 linhas de código em `hooks/agentes.py`, um comportamento.

## Mudança do desenho BP3-S3 e mutantes (nada afrouxou)
- O teste antigo `test_registro_fora_do_prazo_nao_vira_interrompido` afirmava que o agente iniciado fora do prazo nunca vira interrompido; é justamente o que o cartão M2-REFILA-POR-TEMPO muda, e o caso novo tem teste (`test_agente_iniciado_fora_do_prazo_vai_para_interrompidos_com_motivo_tempo`). O renomeado mantém o que ainda vale: a reserva sem id (que nunca começou) fora do prazo não entra.
- M3 da `v0479-bp3-s3-registro.json` (tira o `dentro_do_prazo` de `caidos_da_sessao`) aponta o teste renomeado e segue morto: com o mutante a reserva sem id, de sessão morta e com brief, entraria como `sessao`. M12 (teto `INTERROMPIDOS_MAX`) só acompanhou a linha reescrita e segue morto.
- Rodados por mim no `c21c693f`: `bin/forge-mutante --processos 1 tests/mutantes/v048-refila-por-tempo.json` (M1 a M7 morreram); `--ids M3,M12 tests/mutantes/v0479-bp3-s3-registro.json` (os dois morreram); `--cobertura --base 223f4d83` (linhas 679, 681 e 683 cobertas; a 685 do `except` tem o M6; a 1637 tem o M7); `--conferir --base 223f4d83` (trechos no lugar); `python3 -m unittest tests.test_agentes_refila_por_tempo tests.test_agentes_interrompidos` (47 testes, OK).

## Parecer
Aprovado. O item faz o que o cartão pede, sem afrouxar o BP3-S3: a única asserção removida é a que o cartão inverte, e as guardas antigas e novas têm mutante morto. A1 e A2 são recomendados e viram cartão depois do merge.
