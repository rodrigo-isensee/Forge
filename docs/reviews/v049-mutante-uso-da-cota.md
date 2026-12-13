---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-uso-da-cota
commit: 3552beee9d7db309fe51bf252b1cdcb2b8fb2ccf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (uso da cota de CPU do cgroup, PR 1436)

Etapa E1.1861, brief v049-tech-lead-1003, head 3552beee, base e71f1022. Primeira rodada.

- ci: 3552beee9d7db309fe51bf252b1cdcb2b8fb2ccf verde

Contagem por severidade: 0 bloqueantes, 0 recomendados.

## Parecer
Aprovado. Faz o que o PR A1 de `docs/arquitetura/mutante-carga-e-vez.md` pede, nem mais nem menos: `uso_da_cota_de_cpu` em `bin/forge_apoio_testes.py` é medida pura, ainda sem chamador (ligá-la ao `teto_sem_vez` fica no A2).

- **Falha fechada:** sem medida possível sai `None`, nunca 0: `cpu.max` "max", vazio, malformado ou não positivo (S2); `usage_usec` ausente, não inteiro, negativo ou que volta (S3); relógio parado ou voltando (S4). A divisão só acontece com `t1 > t0` e `cpus > 0` (a cota já é positiva e a afinidade tem ao menos um núcleo).
- **Denominador (X10):** `min(cota/período, afinidade)`, com a cota fracionária sem arredondar; a janela é a constante `JANELA_DA_COTA_S = 3`, não variável de ambiente.
- **Refatoração de `limites_do_cgroup`:** `_ler`, `_pares` e `_cota_em_cpus` saem como funções do módulo e servem às duas medidas. O resultado não muda nos casos cobertos; a única diferença, `memory.stat` com bytes que não são UTF-8, agora cai na conta antiga por `memory.current` em vez de `None`, que é o ramo documentado para "sem os quatro legíveis", sem gatilho.
- **Testes:** 22 casos com fixtures em pasta temporária, relógio, espera e afinidade injetados, nada lê `/sys/fs/cgroup` (o caso do caminho padrão troca o `Path` do módulo e confere o caminho pedido). `chamar` e `quase` fazem exceção e resultado não numérico virarem falha por asserção (E1.1846). Rodei o teste novo no head: `Ran 22 tests`, `OK`.
- **Guardas:** as linhas de guarda mudadas têm mutante declarado nas três specs `tests/mutantes/v049-mutante-uso-da-cota*.json`, até 8 por arquivo, cada um apontando o teste do ramo de falha; a catraca e a `catraca (conferência)` estão verdes no head.
- **Mapa:** `bin/forge-testes` liga `bin/forge_apoio_testes.py` ao teste novo.

Tamanho: cerca de 70 linhas de código a mais em `bin/forge_apoio_testes.py` e 1 em `bin/forge-testes`, dentro do teto H1, um comportamento só. Commits limpos em Conventional Commits em português (teste vermelho na base, implementação, ajuste dos mutantes, merge da develop sem código novo). Fragmento em `changelog.d/` no formato.
