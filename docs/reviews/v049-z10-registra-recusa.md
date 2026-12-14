---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-z10-registra-recusa
commit: 32d9921283bd7a3e6339c3eee60af9b729655004
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2120, PR 1480, E1.2117)

- ci: 32d9921283bd7a3e6339c3eee60af9b729655004 verde

Run 49299218755 (head 32d99212): suíte 10/10, bateria (passos, pareceres, python 3.14, verificações longas, suíte verde), instalação, teto de pulados e árvore já provada verdes; catraca e catraca (conferência) do run 49299218814 verdes; pendente só `bateria (espera parecer)`. A 1.ª rodada (head 692888e4) leu o run 49260107030, verde.

## Revalidação (volta 1, head 32d99212)
Delta lido: `forge-check parecer delta docs/reviews/v049-z10-registra-recusa.md`, intervalo `692888e4..32d99212`; no domínio só `tests/test_hooks_agentes_autor.py` e `tests/mutantes/v049-z10-registra-recusa.json` (A1 do QA); `hooks/agentes.py` sem mudança.
- `tests/test_hooks_agentes_autor.py:143`: o teste da falha calada deixa a comparação com a referência e compara o stderr inteiro com o texto exato da recusa; a hora sai de `desde + expira_s` (36000 s), certa para a reserva `Explore` com id (`prazo_do_registro`, `hooks/agentes.py:515`), com o mesmo `localtime` do código, sem depender do fuso.
- `tests/mutantes/v049-z10-registra-recusa.json`: o mutante novo da guarda `hooks/agentes.py:1523` (a falha de gravar calada) troca o `pass` do `except` de `registrar_recusa` por um `print` no stderr. O `forge-mutante` só com ele recusou pela carga (load1/nproc 1.00 no teto 0.75); troca aplicada à mão numa cópia em `$TMPDIR` (`git archive` do head): o teste novo falha (morto), e o teste de 692888e4 passa com o mutante, o que confirma o furo do A1 do QA e o conserto.
- `forge-mutante --cobertura --base 692888e4`: só a spec editada, nenhuma guarda sem mutante; `--conferir --base 692888e4`: o trecho de cada spec está no lugar.
- `python3 -m unittest tests.test_hooks_agentes_autor`: 19 testes, OK.

## Escopo conferido
1.ª rodada, diff inteiro de `86caa009..692888e4` (um commit, 4 arquivos).
- `hooks/agentes.py:1320`: `recusar_branch_ocupada` chama `registrar_recusa(hook, "branch", {"ativos": len(agentes)})` logo antes do `bloquear`; a mensagem, a regra e o rc 2 ficam iguais. A linha leva só hora, hook, regra, números e o motivo: o nome da branch não entra (o formato é o fixo de `registrar_recusa`, linha 1521).
- `hooks/agentes.py:1466`: `branch` entra no conjunto fechado `MOTIVOS_DA_RECUSA`; sem isso `registrar_recusa` calaria a linha (guarda da linha 1516).
- A função tem dois chamadores, o disparo (linha 1642) e a retomada por `SendMessage` (linha 955); a mudança na função cobre os dois. `ativos=` usa `len(agentes)`, a mesma conta das recusas de teto, memória e duplicado (linhas 1591, 1609, 1624, 1633).
- Falha de gravar continua calada: `registrar_recusa` envolve tudo em `try/except` e `anexar_ao_log` abre com `O_NOFOLLOW | O_NONBLOCK` e só escreve em arquivo regular (linhas 1476-1489), código sem mudança.
- Leitor: `bin/forge_governanca.py:78` (`RECUSA`) aceita `motivo=(\w+)`, então o portão `branch` aparece no `forge-check metricas` sem outra mudança.
- `hooks/agentes.py:35-37`: o docstring RN-6 cita o motivo novo. Fragmento `changelog.d/v049-z10-registra-recusa.md` presente, `CHANGELOG.md` intocado.
- Tamanho (H1): 5 linhas de código, um comportamento. Commit único em Conventional Commits.

## Testes e mutantes
- `tests/test_hooks_agentes_autor.py:129`: confere rc 2, a mensagem da recusa, uma linha só no `recusas.log`, o formato completo (`ativos=2 motivo=branch`) e a ausência do nome da branch na linha.
- `tests/test_hooks_agentes_autor.py:142`: com `recusas.log` como pasta, a gravação falha e o stderr sai idêntico ao da referência; é o ramo de falha da gravação, por comportamento.
- `tests/mutantes/v049-z10-registra-recusa.json`: três mutantes, a chamada removida, `branch` fora do conjunto e o registro sem `ativos`; os três mortos à mão numa cópia em `$TMPDIR` (o `forge-mutante` recusou pela carga da máquina, load1/nproc 1.00 no teto 0.75). `forge-mutante --cobertura --base 86caa009`: nenhuma guarda sem mutante; `--conferir --base 86caa009`: o trecho de cada spec está no lugar.
- `python3 -m unittest tests.test_hooks_agentes_autor`: 19 testes, OK.

## Sondas

## Parecer
Aprovado no head 32d99212 (1.ª rodada em 692888e4; o delta da volta 1 só toca teste e spec de mutantes). A mudança faz só o que a E1.2117 pede: a recusa da branch ocupada passa a contar no `recusas.log` com motivo fechado, sem dado da branch, sem mudar a recusa e sem trocar a recusa por liberação em caso de falha de gravar. Classe C (sensível da catraca): o parecer de segurança e o de QA seguem em paralelo, pelo `forge-check pr`.
