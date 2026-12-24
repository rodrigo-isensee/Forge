---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-causa-do-cgroup
commit: da2510b061c0128cf19e7e22cb69c65f54ac4ab2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049, PR 1692 (E1.3532), etapa E1.3564

- ci: da2510b061c0128cf19e7e22cb69c65f54ac4ab2 verde

## Parecer
Aprovado, sem achados.

**Só a mensagem muda?** Sim. No `teto_sem_vez`, a medida (`agentes.medir`), o piso, o teto e o `if` do veredito são os mesmos da base; `hooks/agentes.py` não está no diff. Comparei a função da base com a do head em 192 cenários simulados (`memory.max` numérico, `max` ou ausente; memória folgada ou curta; com e sem estrangulamento; com e sem cota de CPU; load 0 e 40; 4 e 8 núcleos; com e sem `cpu.stat`): nenhum veredito diferente.

**Com `memory.max` igual a `max`, a causa dita é a verdadeira?** Sim. Nesse caso `limites_do_cgroup` devolve a memória livre como None, o `agentes.medir` lê o load de `/proc`, e a mensagem diz `load1/nproc`, mesmo com `nr_throttled` subindo: o estrangulamento não entrou na medida. `carga_do_cgroup` usa a mesma condição do `medir`. Com `memory.max` ausente, o resultado é o mesmo. Com limite numérico e sem `cpu.stat`, a saída segue "sem medida", como na base.

**Afrouxamento real: não.** Nenhuma recusa virou aviso, nenhum teto mudou, e os testes antigos só ganharam asserções; a que trocou `load1/nproc` por `CPU|load1` ficou mais estrita.

**Hook de outra versão:** sem `limites_do_cgroup`, a função devolve False e vale o texto antigo; o veredito não depende dela.

**Tamanho e testes:** 17 linhas somadas em `bin/forge-mutante`, um comportamento. Cada ramo novo tem teste de comportamento e mutante em `tests/mutantes/v049-mutante-causa-do-cgroup.json`. O autor não conseguiu rodar os mutantes na máquina dele; a prova é o job de mutação do CI neste head, verde. À mão rodei `tests.test_forge_mutante_teto` e `tests.test_mutante_vez_na_pasta`: 24 testes, OK.
