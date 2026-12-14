---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-z10-registra-recusa
commit: 32d9921283bd7a3e6339c3eee60af9b729655004
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1480, recusa da branch ocupada no recusas.log, E1.2122, volta 1)

Revalidação por delta, head 32d99212. A rodada anterior (aprovado em 692888e4) fica no git. Delta lido (`forge-check parecer delta`): `692888e4..32d99212` só toca `tests/test_hooks_agentes_autor.py` (o teste da falha calada agora compara a mensagem exata da recusa, em vez de comparar com uma referência que também falhava) e `tests/mutantes/v049-z10-registra-recusa.json` (um mutante novo: `print` no `except` de `registrar_recusa`). `hooks/agentes.py` e o resto do código de controle não mudaram (`git diff --stat 692888e4..32d99212 -- hooks/ bin/`: vazio); o caminho de ataque revisado na rodada anterior fica como estava.

- ci: 32d9921283bd7a3e6339c3eee60af9b729655004 verde

CI do head lido nos check-runs do sha: suíte 1 a 10, bateria (passos, pareceres, verificações longas, python 3.14, suíte verde), instalação, teto de pulados, catraca e catraca (conferência), todos success; pendente só `bateria (espera parecer)`.

Teste do delta: `python3 -m unittest tests.test_hooks_agentes_autor`, 19 testes OK. Mutantes da spec: o `bin/forge-mutante` recusou pela carga da máquina (load1/nproc 1.00 no teto 0.75), sem contorno; troquei à mão numa cópia descartável (`git archive 32d99212` em pasta temporária, um mutante por vez, com o teste declarado). Os quatro morreram, cada `de` com uma ocorrência: a chamada removida em `hooks/agentes.py:1320` (erro), o motivo fora do conjunto em `:1466` (erro), o registro sem `ativos=` em `:1320` (falha) e o texto extra no `except` de `:1522` (falha). Este último fecha a observação da rodada anterior: o teste agora distingue texto extra impresso quando a gravação falha. A hora esperada no teste vem do mesmo `agentes.time.localtime` do código, então não depende do fuso da máquina.

## Gatilhos
Gatilhos: hook de controle do R-TETO (trava de uma delegação de escrita por branch), escrita em arquivo da pasta do estado

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, o teste do delta e os mutantes trocados à mão. Faltam no PATH gitleaks e semgrep (lacuna); o delta só mexe em teste e na spec de mutantes, sem segredo, dependência nem workflow.
