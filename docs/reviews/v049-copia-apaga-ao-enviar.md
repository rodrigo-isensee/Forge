---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: 3c442e34af6a06a0c73db481e8816592b82bf234
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3051, PR 1615, corte A1 de COPIA-APAGA-AO-ENVIAR), revalidação da volta 1

Rodada 2, só o delta: `forge-check parecer delta docs/reviews/v049-copia-apaga-ao-enviar.md`, intervalo `f24be112..3c442e34` (commit `3c442e34`, volta E1.3050), no domínio `bin/forge-copia`, `tests/test_forge_copia_varrer.py` e as specs `tests/mutantes/v049-copia-apaga-ao-enviar-3.json`, `-7.json`, `-8.json`, `v049-copia-caminho-real.json`, `v049-copia-varrer-apagar.json` e `v049-worktree-remove-segue-link-2.json`; `revalida: sim`. Os pareceres de QA e de segurança da rodada 1 (commits `c3d3af5a` e `0994403e`) ficam fora do domínio.

## Achados
- A4 (recomendado) bin/forge-copia:1197 · o rmtree que falha grava `fica: não consegui apagar`, mas a sobra segue em .lixo sem o prefixo fica- e o terminar_lixo a termina na próxima passada; a linha diz que fica a cópia que já está meio apagada e vai sair. Sugestão: desfecho `falhou: <motivo>`, só para a medida

## Sondas

## Parecer
Aprovado. Os recomendados da rodada 1 fecharam: A1 (o `ls-remote` só por `https:ssh`, `PROTOCOLOS` em `bin/forge-copia:133`, e o `file` injetado só pelo teste) e A3 (a fila confere `head` sha40 minúsculo e `dev` e `ino` inteiros, `bin/forge-copia:816`); o A2 (a `.soltar.jsonl` fora da listagem do varrer comum) segue para o corte A2, como o parecer anterior disse.

O bloqueante A1 da segurança fecha sem abrir caminho: no `--entregues`, o `avaliar` (`bin/forge-copia:973`) e as duas `conferida` do `remover` (`:1162` e `:1180`) passam `pr_mesclado` falso, e a `sujeira` (`:609`) não chama o `head_do_pr_mesclado`. Li os outros chamadores (`grep` de `sujeira(`, `avaliar(`, `conferida(`, `"gh"`): o `apagar` do `limpar` (`:681`) e o `--enviadas` seguem com o padrão verdadeiro, sem mudança de comportamento, e o `enviada()` não roda rede. O A2 do QA fecha: depois da `tentativa`, o único ramo sem par era o `rmtree` que falha, e ele agora grava o desfecho antes de relançar (o A4 acima é só a palavra).

**Corte do A2 da segurança (EACCES do `/proc`): concordo.** Medi aqui, no sandbox, como uid 0: de 205 pids, 203 dão EACCES no `readlink /proc/<pid>/cwd`. Ao pé da letra, a mudança seguraria toda cópia, sempre, e o modo não soltaria nada. A forma que cabe ao `software-architect`, junto do A3 da segurança: EACCES num pid do mesmo uid da varredura (`os.stat('/proc/<pid>').st_uid`) segura; de outro uid, segue.

**Afrouxamento além do declarado: não.** O delta só aperta: tira o PR mesclado (que contava commit como na origem) do `--entregues`, tira o `file` do `ls-remote` e estreita a forma da linha da fila. O afrouxamento real segue o mesmo da rodada 1 (as travas "sem PR aberto" e "uso há menos de 60 min" fora do `--entregues`), coberto pela ordem do dono de 18/12 14:00 e destacado no título; o rótulo `afrouxa-regra` ainda falta no PR (lista vazia) e é do dono (`R-DECISAO`).

**Teto (H1):** `bin/forge-copia` 157+22 = 179 linhas contra `c59d4c9b` (`git diff --numstat`), declarado no PR com `teto: excedido, 179 linhas, ...`. Aceito: a correção do bloqueante tem de entrar neste item e, somada ao corte, já passa das 150; as 13 linhas dos recomendados entraram pela regra da volta, num comportamento só.

Checklist do delta: `R-REVIEW`, `R-NEUTRO`, `R-CUSTO` sem violação. PA-7: AR-12 (specs realinhadas às linhas trocadas; CI de mutação verde nas 15 specs do diff); AR-1 e AR-2 (`bin/forge-mutante --cobertura --base c59d4c9b`: rc=0, nenhuma linha `sem mutante`; cada guarda nova com teste do ramo de falha: as sondas S1 e S2 da segurança viraram teste, mais o commit entre as conferências, a forma da fila, o protocolo e o rmtree que falha); AR-4 e AR-5 (o `copia` do teste roda com `-I` e o `self.env` da classe). Teste rodado na cópia de revisão: `python3 -m unittest tests.test_forge_copia_varrer.Entregues`, 28 testes, OK. Commit único em Conventional Commits, em português.

- ci: 3c442e34af6a06a0c73db481e8816592b82bf234 verde
gh pr checks 1615 no head: suíte 10/10, mutação das 15 specs do diff, catraca, instalação e teto de pulados verdes; só `bateria (espera parecer)` pendente.
