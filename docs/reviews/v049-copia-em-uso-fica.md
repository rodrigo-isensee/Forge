---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-em-uso-fica
commit: 7399bb63b548dcdda9c7bf57880ce5795bcc3b1c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049 (E1.4165, PR 1836, etapa E1.4118)

## Achados
- A1 (recomendado) changelog.d/v049-copia-em-uso-fica.md:2 · "O limpar, pedido à mão" não é exato: o fechamento (bin/forge-fechar:1232 e 1379) também o chama, sem conferir uso. O código não muda neste PR; basta o texto dizer que o limpar e o fechamento seguem sem a conferência.

## Parecer
Aprovado. O diff faz o que a etapa pede, num comportamento só: a varredura não apaga a cópia que um programa vivo ainda usa.

- **Todos os modos que apagam passam pela mesma checagem?** Sim, no `varrer`. O `--apagar`, o `--enviadas` e o `--entregues` saem todos pelo `remover`, que chama `em_uso` antes do rename e de novo no `.lixo/`, antes do `rmtree`. A sobra do `.lixo/` passa pela mesma função no `terminar_lixo`. Ficam de fora, sem mudança, o `limpar` e o fechamento (A1).
- **Leitura negada conta como em uso?** Sim. Só "não existe" e "processo sumiu" são ignorados; qualquer outro erro do `/proc` vira motivo para a cópia ficar, e a cópia que não se lê inteira também fica. Conferido com negação de verdade, que o PR declarava não verificada: neste sandbox, 489 processos negam e a cópia vazia ficou, com o erro no motivo.
- **O caso contrário também vale?** Com a negação da máquina fora da conta (apoio dos testes), a cópia livre sai, o processo com cwd numa subpasta segura e diz o pid, e a vizinha de nome parecido não é segurada por engano.
- **O valor esperado trocado em `Entregues.test_proc_ilegivel_conta_como_em_uso`:** correto, e mais exigente. `em_uso` devolve agora o motivo ou `None`, não mais verdadeiro ou falso. O teste passou a usar uma pasta que existe: com a de antes, que não existe, o motivo viria da leitura da cópia, e o teste passaria sem provar nada sobre o `/proc`. A mesma pasta dá `None` com o `/proc` legível.
- **O apoio `tests/proc_legivel.py`** esconde só a negação do `/proc`, e só nos testes. A regra da negação tem teste próprio, com erro fingido em `fd`, `cwd` e `root`, e o apoio tem mutantes declarados em `tests/mutantes/v049-copia-em-uso-fica-2.json`.
- **`aberto()` do `tmp_pack`:** mesma decisão de antes, agora pelo laço comum `segurado()`.
- **Efeito colateral declarado:** onde algum processo sempre nega a leitura (sandbox, usuário comum) ou não há `/proc`, a limpeza automática não solta cópia e diz por quê. Está no PR, no changelog e no critério de reversão.

afrouxamento real: não. Nenhum controle fica mais fraco: toda cópia que o `--entregues` segurava por uso continua segura, e a conferência passa a valer nos outros modos e na sobra do `.lixo/`. As duas isenções de mutante são de guardas que mudaram de lugar, com mutante que as cobre.

Testes: `tests/test_forge_copia_em_uso.py` (9) e `tests/test_forge_copia_varrer.py` (135) passaram aqui. A suíte e a mutação são as do CI.

- ci: 7399bb63b548dcdda9c7bf57880ce5795bcc3b1c verde
