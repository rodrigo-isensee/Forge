---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-neutro-gancho-da-config
commit: 3c8ede08dbaa7a7de2000e2426d6adce1b3cec62
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (E1.3940, PR 1725), revalidação após a junção da develop

Gatilhos: arquivo de controle do Forge (`bin/forge-check`), execução de programa vindo da configuração da cópia lida.

afrouxamento real: não. A junção não tira regra, guarda nem asserção deste PR. Os dois motivos da catraca são o arquivo protegido e um teste novo que é pulado onde o git é antigo; nenhum teste existente ganhou pulo.

Aprovado: a junção não enfraquece a proteção deste PR, nem o PR a da `develop`. Nenhum achado novo.

- ci: 3c8ede08dbaa7a7de2000e2426d6adce1b3cec62 verde

Fora dessa linha ficam a catraca, que espera só o rótulo do dono, e a bateria, que espera os pareceres.

Achados anteriores: A1 a A4 seguem fechados; o código e os testes deles não mudaram.

Delta lido: `7d7fcac6a..3c8ede08d`, em `bin/`, `hooks/`, `scripts/` e `tests/config.json`.
- Conflito: só o MAPA de `bin/forge-testes`; ficaram as linhas dos dois lados.
- O diff do PR em `bin/forge-check`, `bin/forge_patch.py`, `tests/` e `changelog.d/` tem o mesmo `git patch-id` antes e depois da junção.
- Da `develop` para o PR: `git()`, `git_sem_filtros` e a conferência de submódulo ficaram como estavam no `bin/forge-check`. As outras mudanças dela na leitura do git acrescentam proteção.
- Do PR para a `develop`: o salvamento da área (`bin/forge-check:7444`) usa o `GIT_NEUTRO` e recebe a opção que o PR acrescenta, sem perder guarda.

Provas:
- Local: `tests.test_git_neutro` e `tests.test_forge_patch`, 76 testes, OK, 1 pulado (git 2.53); `tests.test_area_git_neutro`, 6 testes, OK.
- CI (run 51629268918): as dez partes da suíte, o teto de pulados, a instalação e a mutação das quatro specs verdes.
- Catraca, rodada aqui contra a `develop` em `9955b7436`: duas linhas, arquivo protegido e pulos de 41 para 43.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e testes locais em repositório descartável.
