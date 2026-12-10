---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-semaforo-real
commit: 2431bc80258c3cf11bbb6e00636d2a0f2bef5d32
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1252, revalidação da volta 3, E1.625)

Rodada anterior: o parecer no 0ec4ccae (no git, commit 3faebabe), reprovado pelo A2. Esta volta lê só o delta do domínio.

- ci: 2431bc80258c3cf11bbb6e00636d2a0f2bef5d32 run 47576009159 success (10 partes da suíte, passos, verificações longas, pareceres, python 3.14, instalação, teto de pulados); run 47576009226 success (`catraca` e `catraca (conferência)` verdes); pendente só `bateria (espera parecer)`, que espera este parecer
- delta: `forge-check parecer delta` 0ec4ccae..2431bc80: nenhum arquivo do domínio mudou; fora dele só `tests/test_forge_mutante_teto.py`, relido por ser o teste do controle e o alvo do A2: cb88e31e tira o `@unittest.skipUnless` (agora `tests/test_forge_mutante_teto.py:202-203` é comentário), 2431bc80 só acrescenta texto de docstring e comentário com as sondas S1 e S2; nenhuma linha executável nova
- local: `tests.test_forge_mutante_teto`, 13 testes OK no 2431bc80; `grep skip` no arquivo só acha o comentário

## Gatilhos
Gatilhos: controle do Forge (trava de recursos do forge-mutante), variável de ambiente que substitui medida

## Detalhe dos achados anteriores
**A1 (recomendado).** Fechado no 5cd78fb6 (rodada anterior); o delta não toca `bin/forge-mutante`, o fechamento segue valendo e a S1 está fixada em `test_folga_do_cgroup_nao_passa_do_memavailable`.

**A2 (bloqueante).** Fechado no cb88e31e: o decorador saiu, o teste `test_sem_forge_proc_o_teto_le_o_proc_real` continua e passa, e a catraca (conferência) do head está verde (run 47576009226), o que refaz a S2 com o resultado esperado. O delta não trouxe defeito novo.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`, leitura do diff do teste do controle, o módulo de teste afetado, `gh pr checks 1252` e `gh run view` (headSha das duas runs igual ao head); nenhum mutante local (a mutação é do CI). Varredura de segredos não se aplica (delta sem configuração nem credencial).
