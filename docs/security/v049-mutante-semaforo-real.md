---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-semaforo-real
commit: 0ec4ccae7cca6b2914623349c4e2ed826c30bfda
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1252, revalidação da volta 2, E1.618)

Rodada anterior: o parecer no 4bf7dbd7 (no git). Esta volta lê só o delta do domínio.

- ci: 0ec4ccae7cca6b2914623349c4e2ed826c30bfda run 47574385251 success (10 partes da suíte, passos, verificações longas, pareceres, python 3.14, instalação); run 47574385313 failure: `catraca (conferência)` e `catraca` vermelhas por R-CONFORMIDADE (pulos em tests/ de 41 para 43)
- delta: `forge-check parecer delta` 4bf7dbd7..0ec4ccae, no domínio só `bin/forge-mutante`: `folga_real_do_cgroup` devolve `min(folga, memoria_disponivel())` com `FORGE_CGROUP` (`bin/forge-mutante:1306`) e a nova `memoria_disponivel` (`bin/forge-mutante:1309-1316`: MemAvailable de FORGE_PROC ou /proc; ilegível, infinito); lido também o teste do controle `tests/test_forge_mutante_teto.py`, por causa da catraca
- local: `tests.test_forge_mutante_teto`, 13 testes OK no 0ec4ccae

## Gatilhos
Gatilhos: controle do Forge (trava de recursos do forge-mutante), variável de ambiente que substitui medida

## Achados
- A2 (bloqueante) tests/test_forge_mutante_teto.py:201 · o @unittest.skipUnless novo deixa a catraca do head vermelha (R-CONFORMIDADE, pulos de 41 para 43: o decorador conta duas vezes no AST); tirar o decorador (o CI roda em Linux, /proc/meminfo existe) ou pedir ao dono o rótulo afrouxa-regra

## Sondas
- S1 · FORGE_PROC=proc falso (loadavg 0, MemAvailable 0,5 GB) FORGE_CGROUP=cgroup falso (memory.max 1 PiB, anon 1 GiB, kernel 1 GiB) FORGE_NPROC=4, teto_sem_vez em processo no 0ec4ccae · espera: recusa (0.5 GB livres) · obtido: recusa, memória 0.5 GB livres abaixo do mínimo 3.0
- S2 · job catraca (conferência) da run 47574385313 no head 0ec4ccae · espera: verde · obtido: skip/skipIf/skipUnless/expectedFailure em tests/ subiram de 41 para 43, exit 1

## Detalhe dos achados
**A1 (recomendado, rodadas anteriores).** Fechado no 5cd78fb6: com `FORGE_CGROUP`, a folga do cgroup fica no teto do MemAvailable (`bin/forge-mutante:1306`), a mesma semântica do hook (`hooks/agentes.py:167`, o FORGE_CGROUP só aperta). A S1 repetida no head recusa; o teste `test_folga_do_cgroup_nao_passa_do_memavailable` a fixa. Sem `meminfo` legível, `memoria_disponivel` devolve infinito e a folga do cgroup vale sozinha, igual ao `except: pass` do hook; não é defeito novo: quem apaga o `meminfo` de `FORGE_PROC` já forja a medida inteira sem custo, e o `/proc` real é sempre legível.

**A2.** Defeito provado (S2) no teste do controle trazido por este delta (`tests/test_forge_mutante_teto.py:201`, `test_sem_forge_proc_o_teto_le_o_proc_real`). Não é caminho de ataque: é o portão R-CONFORMIDADE vermelho no head, que impede o merge e não se contorna. Severidade baixa. Correção mínima: remover só a linha 201 (o decorador), mantendo o teste; alternativa, o rótulo `afrouxa-regra` do dono com o motivo. Esforço P; dono tech-lead (autor da volta). Com a catraca verde no head novo, o A2 fecha; o resto do delta está sem defeito.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`, leitura do delta, a S1 em processo com arquivos falsos em pasta temporária (e a variante sem `meminfo`), o módulo de teste afetado, o log da catraca do CI; nenhum mutante local (a mutação é do CI). Varredura de segredos não se aplica (delta sem configuração nem credencial).
