---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-semaforo-real
commit: 4bf7dbd7c8ff9124cc22dba1181f8f4668008b64
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1252, revalidação da volta 1, E1.612)

Rodada anterior: o parecer no a0dbd86 (no git). Esta volta lê só o delta do domínio.

- ci: 4bf7dbd7c8ff9124cc22dba1181f8f4668008b64 run 47571286145 success (10 partes da suíte, passos, verificações longas, instalação, teto de pulados, catraca e conferência verdes); só `bateria (espera parecer)` pendente, à espera deste parecer
- delta: `forge-check parecer delta` a0dbd86..4bf7dbd7, no domínio só `bin/forge-mutante`: docstring da `folga_real_do_cgroup` (`bin/forge-mutante:1290-1294`), que cita a decisão do dono de 16:29 e registra que o shmem (tmpfs) fica fora da métrica; nenhuma linha executável mudou
- local: `tests.test_forge_mutante_teto`, 11 testes OK no 4bf7dbd7

## Gatilhos
Gatilhos: controle do Forge (trava de recursos do forge-mutante), variável de ambiente que substitui medida

## Achados
- A1 (recomendado) bin/forge-mutante:1327 · aberto, a volta 1 não o tratou: com FORGE_CGROUP setado a folga do cgroup substitui a memória sem o teto do MemAvailable que o hook aplica (hooks/agentes.py:167); S1 repetida no head segue com 1048574.0 GB; corrigir antes do merge (R-REVIEW)

## Sondas
- S1 · FORGE_PROC=proc falso (loadavg 0, MemAvailable 0,5 GB) FORGE_CGROUP=cgroup falso (memory.max 1 PiB, anon 1 GiB, kernel 1 GiB) FORGE_NPROC=4, teto_sem_vez em processo no 4bf7dbd7 · espera: recusa (0.5 GB livres) · obtido: devolve None, 1048574.0 GB livres

## Detalhe dos achados
**A1.** Estado: aberto, igual ao a0dbd86 (a linha passou de 1325 a 1327 só pelas duas linhas do docstring). Severidade baixa, correção mínima e dono como na rodada anterior: em `teto_sem_vez`, com `FORGE_CGROUP` setado, `folga = min(folga, MemAvailable de FORGE_PROC ou /proc)`, com um teste que repete a S1 e espera a recusa; esforço P; dono tech-lead. É `recomendado` de segurança, então volta ao autor e é corrigido antes do merge, não vai a ideias.

**Delta novo (shmem no docstring).** Não é defeito novo: o comportamento já existia no a0dbd86 e segue a métrica decidida pelo dono (16:29 de 05/12, anon + kernel). Caminho de ataque para afrouxar a trava enchendo tmpfs: o agente precisaria ocupar memória de verdade para ganhar folga fictícia, e na base `FORGE_PROC` já forja a medida sem custo; sem ganho de capacidade, fica registrado só no docstring, como está.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`, leitura do delta, a S1 em processo com arquivos falsos em pasta temporária, o módulo de teste afetado; nenhum mutante local (a mutação é do CI). Varredura de segredos não se aplica (delta só de docstring).
