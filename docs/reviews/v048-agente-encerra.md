---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-agente-encerra
commit: fcff0eb59fc835980779edd51a13d5be179724cb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (AGENTE-ENCERRA-NA-ENTREGA, decisão do dono 1c, PR 1077, revalidação delta volta 1, E14.933; confirmação de delta zero, E14.945)

- ci: fcff0eb59fc835980779edd51a13d5be179724cb verde

- delta lido: `forge-check parecer delta` deu o intervalo `ddc32651..fcff0eb5` e estes arquivos no domínio: `changelog.d/v048-agente-encerra.md`, `hooks/agentes.py`, `tests/mutantes/v048-agente-encerra.json`, `tests/mutantes/v048-agente-encerra-2.json`, `tests/mutantes/v048-agente-encerra-5.json` e `tests/test_agente_encerra.py`. O resto foi lido na 1ª rodada (b256052b). O critério é o mesmo, sem `critério mudou:`.

- confirmação de delta zero (E14.945): `git diff --stat fcff0eb5 ee430a5b` só toca `docs/qa/`, `docs/reviews/` e `docs/security/`. O código revisado é o mesmo, e o veredito também. O CI do fcff0eb5 está verde (run 46564656787), e o do head ee430a5b também (`gh pr checks 1077`).

## Parecer
Aprovado. A1 da 1ª rodada está resolvido. `so_da_branch` não roda mais na raiz da sessão. Ela roda na cópia que o brief nomeia (`copia_do_brief`, `hooks/agentes.py:835-840`). O caminho real só vale se ficar direto em `~/.forge-contrib/wt` ou em `<raiz>/.forge/wt` e for uma pasta. Fora disso, volta a valer a raiz, e nesse caso nada encerra, que é o comportamento seguro. Segui a sugestão da 1ª rodada, e o teste agora reproduz o ambiente real. Em `RaizSemBranch`, a raiz apaga a branch e o commit conferido fica só no clone. Esse teste encerra, e os casos de cópia fora da pasta e de cópia inexistente seguem ativos (M30, M35).

Também li o resto do delta, que vem dos achados da segurança. Cito esses achados sem refazer o parecer dela. `Base-sha:` passou a ser obrigatório e sai sempre do rev-list (`:894`). Com isso, a base apagada não traz o histórico inteiro, e um `Base-sha:` que não resolve faz o rev-list falhar, então nada encerra. A conferida só conta a partir do minuto de início do registro (`:824`). A do mesmo minuto não conta, o que erra para o lado seguro, porque o agente fica ativo. O brief de parecer não encerra (`ETAPAS_DE_PARECER`, igual à do forge-check, e o teste confere isso). Nomes e funções seguem curtos. O changelog descreve os dois limites novos.

Tamanho (H1): há 127 linhas de código adicionadas em `hooks/agentes.py` contra o `Base-sha` 7cc653a3, para um comportamento só. Cabe no teto.

Rodei estas ferramentas só no diff. `tests.test_agente_encerra` e `tests.test_hooks_agentes_autor` deram 45 OK. Os 23 mutantes de `tests/mutantes/v048-agente-encerra{,-2,-5}.json` morreram, entre eles o M6, o M11, o M12 e o M15 editados e os novos M29 a M35. `bin/forge-mutante --cobertura --base ddc32651` cobre as linhas de guarda novas (`:824`, `:838`, `:840`, `:864` e `:877`). A suíte inteira fica a cargo do CI acima.
