---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-create-sem-dica
commit: b9dab0b55245ad6d304f228d7f1112b037222324
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049-abrir-pr-create-sem-dica (E1.1131, GH-DICA-EVENT-LISTEN)

- ci: b9dab0b55245ad6d304f228d7f1112b037222324 verde

Gatilhos: ferramenta de fluxo que abre PR (saída do `gh pr create` exibida ao operador e lida pelo Jarvis).

Diff `7f062093..b9dab0b5` lido inteiro na cópia própria: `bin/forge-abrir-pr:255-261`, `bin/forge-testes:178` (módulo novo na tupla), fragmento do changelog, `tests/test_abrir_pr_create_sem_dica.py` e o JSON de mutantes.

## Conferência
- **A URL nunca se perde:** `print(r.stdout)` (`bin/forge-abrir-pr:257`) roda antes do teste de rc, nos dois caminhos; o ataque 1 a exige no stdout e a guarda de `:257` está em `tests/mutantes/v049-abrir-pr-create-sem-dica.json` (morta, conferida pelo QA em rodada própria).
- **rc diferente de 0:** o stderr sai inteiro (`:259`), seguido do código (`:260`) e rc 1; sem a mensagem de sucesso (ataque 2). Nada é filtrado por texto, então não há analisador novo a contornar.
- **rc 0 descarta o stderr inteiro:** busquei no executável do `gh` instalado (2.106.0) as mensagens que o `pr create` escreve no stderr. Além da dica do `event listen`, só `Warning: <n> uncommitted change(s)`, e o cabeçalho `Creating draft pull request for <head> into <base> in <repo>`, que só sai com terminal interativo (aqui a saída é capturada, então já não sairia). Nenhum dos dois carrega decisão de segurança: branch, base e rascunho são fixados pelo próprio script no argv (`:255`, `--draft --base ... --head <branch atual>`, ataque 4 confere o argv exato), e `conferir_remoto` (`:91-98`) exige `origin/<branch>` igual ao HEAD antes de chamar o `gh`; o PR leva exatamente o HEAD enviado, e mudança local não commitada não entra nele. O descarte só perde um aviso de conveniência local, sem caminho de ataque.
- **Saída exibida:** stdout e stderr do `gh` já iam crus ao terminal antes (sem captura); repassá-los crus não muda a superfície (o texto vem do `gh` e do GitHub, não da branch).
- **Afrouxa regra?** Não: o diff não toca `docs/regras/`, `tests/config.json`, hooks, workflows nem as checagens de `faltas` antes do `gh`; a tupla `FORGE_CHECK` só ganha o módulo novo.
- **Log de mutantes com a linha `rc=0` à mão:** o JSON da branch só traz as especificações; o QA rodou o `forge-mutante` por conta própria no mesmo head (4 mortos, rc 0 medido do shell), o que torna a linha à mão irrelevante para a prova.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado: `tests.test_abrir_pr_create_sem_dica` (4 testes, OK, `FORGE_SUITE_PROCS=1`). CI do código no head `b9dab0b5`: run `48246388587` (CI), `48246388582` (Catraca) e `48246388622` (Obsoletas) com conclusão `success`. Leitura do executável do `gh` por varredura de bytes (o `strings` não está no ambiente).
