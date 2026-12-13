---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-uso-da-cota
commit: 3552beee9d7db309fe51bf252b1cdcb2b8fb2ccf
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (uso da cota de CPU, PR 1436, E1.1863)

Gatilhos: controle do Forge (medida de carga do semáforo do mutante, `bin/forge_apoio_testes.py`, ainda sem chamador).

- ci: 3552beee9d7db309fe51bf252b1cdcb2b8fb2ccf verde (run 49152066755: suíte 10/10, baterias, instalação, teto de pulados; catraca 49152066775 verde).
- Depois de 3552beee só os commits de parecer 27e4810b (review) e 124a37b6 (QA), em `docs/`.
- Rodado aqui: `python3 -m unittest tests.test_mutante_uso_da_cota` (22 testes, OK) e as sondas abaixo, com `FORGE_CGROUP`/`raiz` simulados fora da árvore.
- Contagem por severidade: crítica 0, alta 0, média 0, baixa 2 (A1, A2), informativa 0.

## Ataques do brief
1. cgroup forjado ou ausente: `cpu.max` ausente, diretório, bytes não UTF-8, `abc def`, `max`, `max 100000`, um campo só, vazio, `1.5 1` dão None nas duas funções (`:20-23`, `:33-36`); `cpu.stat` ausente, sem `usage_usec`, com lixo, negativo ou que volta dão None (`:72-76`, `:92`). Não derruba nem infla, salvo os valores fora da faixa do kernel de A1 e A2 (exceção em vez de None). Um `cpu.stat` forjado dá fração sem teto (sonda: 166666,7); só quem controla o ambiente forja, e inflar aperta.
2. Cota zero, negativa ou período zero/negativo: None (`:37-38`, cobertos pelos testes). Relógio parado ou voltando: None (`:92`). Uso negativo: impossível (`u1 < u0` dá None). Furo: cota positiva com período enorme vira 0.0 e divide por zero em `:94` (A1).
3. Caminho do cgroup: o código não lê `/proc/self/cgroup`; a raiz é `/sys/fs/cgroup` fixa ou `FORGE_CGROUP` (`:15`), sem confinamento (`/sys/fs/cgroup/../../tmp/x` aceito). Não explorável: é o substituto de teste já registrado nos pareceres de `v048-piso-pelo-cgroup` e `v049-mutante-teto-sem-vez`; quem põe a variável no ambiente do dono já pula o semáforo com `FORGE_ENTRADA=push`, e o arquivo lido só vira número. Sem poder novo.

## Achados
- A1 (bloqueante) bin/forge_apoio_testes.py:94 · defeito provado (S1, S2): cpu.max com cota positiva e período enorme dá cota 0.0 e ZeroDivisionError em :94; cota enorme dá OverflowError em :39 (também em limites_do_cgroup :62). O contrato (:81-83) é None. Correção: em _cota_em_cpus, pegar ArithmeticError e só devolver razão > 0.
- A2 (bloqueante) bin/forge_apoio_testes.py:94 · defeito provado (S3): usage_usec de 401 dígitos dá OverflowError na divisão de :94 em vez de None (contrato de :81-83). Correção: pegar OverflowError nessa conta e devolver None, com um teste de abuso para cada sonda.

## Sondas
- S1 · cpu.max "1 1" seguido de 400 zeros, cpu.stat 0 e 3000000, afinidade 4 · espera: None · obtido: ZeroDivisionError: division by zero
- S2 · cpu.max "1" seguido de 400 zeros e " 1", mesmo cpu.stat · espera: None nas duas funções · obtido: OverflowError: integer division result too large for a float
- S3 · cpu.max "200000 100000", cpu.stat usage_usec 0 e depois "1" seguido de 400 zeros · espera: None · obtido: OverflowError: int too large to convert to float

## Detalhe dos achados
A1 e A2. Evidência: sondas S1 a S3 (script em `$TMPDIR`, chamando `uso_da_cota_de_cpu` com `raiz`, `dormir`, `relogio` e `afinidade` injetados). Caminho de ataque: nenhum externo; o kernel limita o período a 1000-1000000 µs e o contador cabe em 64 bits, então só o `FORGE_CGROUP` do dono chega lá. Bloqueia por ser defeito de comportamento provado contra o contrato da função (None, nunca exceção; falha fechada) e contra o ataque 2 do brief (não dividir por zero): quando o PR A2 ligar a medida ao semáforo, a exceção sobe ao chamador, e num hook o ADR 0003 libera o disparo. É a mesma classe do A1 de `docs/security/v048-piso-pelo-cgroup.md` (`ArithmeticError` fora do `except`), agora em código novo. Severidade: baixa. Correção mínima: `_cota_em_cpus` com `except (ValueError, ArithmeticError)` na conversão e na divisão e `return razao if razao > 0 else None`; em `:94`, `try`/`except OverflowError: return None`; um teste por sonda. Esforço: P. Dono: autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas de varredura de segredo, SAST e de workflow fora do PATH (lacuna registrada; o diff não toca workflow, dependência nem segredo). Revisão estática do diff `e71f1022..3552beee`.
