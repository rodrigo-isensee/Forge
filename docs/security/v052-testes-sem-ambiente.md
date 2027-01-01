---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-sem-ambiente
commit: 41b1814ce68a8007781267b0d3d49d6e64ddc177
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, testes que não dependem da carga nem do ambiente (E900.1157, PR 2016)

afrouxamento real: não. Só arquivos de `tests/` e o fragmento do changelog mudam; nenhum hook, script ou workflow. Nenhuma asserção sai, nenhuma fixture muda e nada passa a ser pulado.

Gatilhos: nenhum.

- ci: 41b1814ce68a8007781267b0d3d49d6e64ddc177 verde

## Achados

## Sondas

## Respostas do brief
1. **Credencial e `gh`: o teste não os alcança.** O ambiente do caso perde `GH_*` e `GITHUB_*` (`tests/test_jarvis_soltar.py:103-104`), o HOME é temporário e um `gh` falso sem login vem antes no PATH (`:99`). O atalho chama o `gh` pelo nome (`scripts/jarvis-forge:480-481`), então acha o falso. O teste novo usa valores de mentira e um `gh` espião, e confere que o espião não foi chamado e que o atalho passou pela leitura do `gh`. Nenhuma mensagem mostra o valor de uma credencial.
2. **HOME próprio da fixture: não esconde recusa nas comparações feitas.** O HOME declarado pela fixture ainda prevalece (`tests/test_hooks.py:879`). As fixtures sem HOME declarado que citam `~` ou HOME na entrada, em três hooks (conformidade, parecer e agentes) e fora as de PID e de prazo de produção, são 41: com o HOME próprio e com outro HOME, temporário e vazio, a decisão foi a mesma nas 41, 27 delas recusas. As demais não foram comparadas uma a uma; nelas vale a suíte verde do CI, com os mesmos esperados. A recusa por pasta vigiada continua coberta por fixtures que declaram o HOME.
3. **Prazo por módulo: o travamento ainda reprova.** O limite de 120 s passa da soma para cada módulo (`tests/apoio_carga_dirigida.py:31`), e o módulo que trava encerra com erro e a pilha. O teto de fora (`:45`) cresce com o número de módulos e só decide quando um processo filho segura a saída: nesse caso a reprovação demora mais, mas não some. Não é proteção de segurança que enfraquece.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff e do código que ele exercita; `tests/test_ambiente_git.py` (39 testes, `OK`) e `tests/test_jarvis_soltar.py` (27 testes, `OK`); a comparação de HOME em pasta temporária; o CI do head (run 52783076702), com a suíte e a mutação. `tests/test_hooks.py` não rodou aqui: vale o CI.
