---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-curinga
commit: d54c9a0024acc50389d04c5514386996c4e8adae
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 (E1.4352, PR 1904), volta por delta

Gatilhos: controles do Forge (teste do hook `conformidade`, política `pr_criar`).

- ci: d54c9a0024acc50389d04c5514386996c4e8adae verde

afrouxamento real: não. Nenhum controle mudou desde o parecer de 01400bf8: o delta só acrescenta prova. O rótulo pendente vem das duas condições por caractere já tratadas naquele parecer, trocadas pela biblioteca padrão com o mesmo resultado.

## Delta lido
`forge-check parecer delta` e `git diff`, de 01400bf8 a d54c9a00:
- **Trava intacta:** nada mudou em `hooks/`, `.githooks/`, `.github/`, `bin/`, `scripts/`, `docs/regras/`, `agents/`, `skills/` e `tests/config.json`.
- **Provas:** `tests/test_conformidade_abrir_pr_papel.py` só ganhou linhas (o `import` e dois testes, linhas 161-177). Nenhum caso saiu nem mudou; o teste de custo limitado segue igual (linhas 148-159).
- **Mutantes:** em `tests/mutantes/v049-abrir-pr-papel-6.json`, os dois mantêm o mesmo corte no hook; mudou só o teste que os barra, agora um que conta preparos ou lê o texto preparado, sem relógio.
- O resto é o fragmento e os pareceres da rodada anterior.

## Achados anteriores
A1 (custo do casamento) e A2 (lista do shell): seguem fechados; o delta não toca o código deles.

## O que foi conferido
- Os dois testes novos exercem a função real: o `mock` só conta as chamadas e repassa cada uma à biblioteca padrão. Os padrões são próprios de cada teste, então o preparo guardado por outro teste não esconde a falha.
- Rodados aqui no head: os dois testes novos e o de custo limitado, verdes. A suíte inteira (10 partes) e a mutação (6 specs) são as do CI, verdes nesse head.
- **Texto público:** o commit, o fragmento e os testes do delta não ensinam desvio.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta e os três testes acima. Não verificado: o texto dos logs do CI (só o estado dos checks). Varredura de segredos e de dependências não rodou aqui; o delta não toca credencial nem dependência.
