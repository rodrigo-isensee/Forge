---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-semaforo-real
commit: a0dbd86da9d12627099e718eb95d1d32cd4c5df6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1252, MUTANTE-SEMAFORO-MEDIDA-NAO-CONFIAVEL, E1.550)

Escopo: `bin/forge-mutante` (`folga_real_do_cgroup` e `teto_sem_vez`), `tests/test_forge_mutante_teto.py`, a spec `tests/mutantes/v049-mutante-semaforo-real.json` e o fragmento, diff `d2dd4dd2..a0dbd86`.

- ci: 09b0ef7ffd3fe7b7330d8ad69b4baa85781b026d suíte verde (10 partes, passos, verificações longas, instalação, teto de pulados); catraca vermelha só pela R-QA (mutante faltando em `bin/forge-mutante:1295` e `:1299`, o A1 e o A2 do QA) e bateria (pareceres) vermelha pela R-REVIEW (review e QA não aprovados), sem relação com segurança; parecer delta a0dbd86..09b0ef7f sem arquivo do domínio (E1.554)
- local: `tests.test_forge_mutante_teto`, 9 testes OK no a0dbd86

## Gatilhos
Gatilhos: controle do Forge (trava de recursos do forge-mutante), variável de ambiente que substitui medida

## Achados
- A1 (recomendado) bin/forge-mutante:1325 · com FORGE_CGROUP setado a folga do cgroup substitui a memória sem o teto do MemAvailable de /proc que o hook aplica (hooks/agentes.py:167, "FORGE_CGROUP só aperta"): um cgroup forjado passa a afrouxar a trava (S1); limitar a folga pelo MemAvailable quando FORGE_CGROUP vier setado

## Sondas
- S1 · FORGE_PROC=proc falso (loadavg 0, MemAvailable 0,5 GB) FORGE_CGROUP=cgroup falso (memory.max 1 PiB, anon 1 GiB, kernel 1 GiB) FORGE_NPROC=4, teto_sem_vez em processo · espera: recusa como na base (0.5 GB livres) · obtido: base recusa; head segue com 1048574.0 GB livres

## Detalhe dos achados
**A1.** Evidência: `bin/forge-mutante:1295` lê `FORGE_CGROUP` e `:1325` troca a memória do hook pela folga sem limite. No hook, `hooks/agentes.py:174-178` faz `min(livre, MemAvailable)` quando `FORGE_CGROUP` está setado: a variável só aperta. Caminho de ataque: quem roda o forge-mutante (um agente) e quer a rodada mesmo sem a vez exporta `FORGE_CGROUP` apontando para dois arquivos escritos por ele; a trava de memória cede e a rodada pesada roda na máquina apertada (disponibilidade do container, as quedas da ordem do dono de 04/12). Proporcionalidade: na base, `FORGE_PROC` sozinho já forja o MemAvailable e passa (sondado: 32 GB forjados, a rodada segue), então a capacidade do atacante não cresce; o que regride é a invariante declarada da família, e a variável vira mais um escape sem registro no forge-mutante. Severidade: baixa. Correção mínima: em `teto_sem_vez`, com `FORGE_CGROUP` setado, `folga = min(folga, MemAvailable de FORGE_PROC ou /proc)`, igual ao hook, com um teste que repete a S1 e espera a recusa. Esforço: P. Dono: tech-lead (autor do PR 1252).

## Ataques conferidos
Os seis ataques do corpo do PR, cada um com o teste que o cobre: 1 `TetoSemAVez.test_cache_de_arquivo_nao_conta_como_uso`; 2 e 3 `test_anon_mais_kernel_apertado_recusa_com_a_causa` (o conserto não afrouxa com anon + kernel apertado; a causa e o valor saem certos); 4 `test_sem_kernel_no_stat_vale_a_medida_do_hook`; 5 `FolgaRealSemCgroupReal.test_proc_simulado_nao_le_o_cgroup_real`; 6 os testes E1.358 de `TetoSemAVez`, verdes.

Conferido além do PR:
- Arquivo do cgroup ausente, `memory.max` com `max`, `memory.stat` sem `anon` ou `kernel`, conteúdo não numérico: a função devolve None e vale a medida do hook (a de antes), sem afrouxar. Valor negativo fica em 0 (`max(0.0, ...)`), que recusa.
- Leitura fora do permitido: a função só lê dois nomes fixos (`memory.max`, `memory.stat`) sob a raiz dada e imprime só um número; nada do conteúdo vaza na mensagem nem na exceção. Quem aponta `FORGE_CGROUP` para outro lugar só lê o que já lê por conta própria.
- Contorno da trava sem variável: no caminho real, a medida passa a ignorar o cache de arquivo, a métrica ordenada pelo dono (anon + kernel; Histórico 04:26 de 05/12); a linha da guarda `carga / nproc >= teto or memoria < piso` não muda.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sondas em processo sobre cópias de `bin/` e `hooks/` da base e do head (arquivos falsos em pasta temporária), o módulo de teste afetado; nenhum mutante local (a mutação é do CI). Varredura de segredos não se aplica (diff sem credencial).
