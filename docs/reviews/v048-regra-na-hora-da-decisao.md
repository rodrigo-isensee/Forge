---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-regra-na-hora-da-decisao
commit: 71c1f9965e91ae110f7b2862024afe1c858e6b22
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1003, PR 1093, regra na hora da decisão)

Diff lido: `origin/develop...71c1f996` (base 139e8663), 5 arquivos, 1 commit.

## Parecer
Aprovado. `R-DECISAO` ("Decisão só vale gravada") passa a dizer que a decisão do dono que muda regra vira PR na hora; o invariante novo em `tests/config.json` protege a frase e nenhum dos 40 invariantes de `R-DECISAO` sumiu: todos casam no texto novo.

Compactação conferida linha a linha, sem regra retirada:
- "usuário" virou "dono" nas linhas 13, 18, 21 e 38; ficam "o que o usuário disse" (l. 23) e "o que o usuário faz" (l. 38) porque os invariantes os exigem (`tests/config.json:722` e `:730`).
- "retrospectiva" virou "retro" (l. 35) e saiu o `(KANBAN.md)` da l. 38: o painel `## Aguardando o dono` e o `forge-check movimento` seguem nomeados.
- Os outros cortes são só pontuação e artigo ("Senão vira", "a fala literal", "é mudança que"), sem mudar o sentido.
- Saldo: as 7 linhas mudadas passam de 1868 para 1860 caracteres (-8), sem linha nova; `tests.test_orcamento_instrucao` está verde.

Teste e mutantes: `tests/test_regra_na_hora_da_decisao.py` lê a linha da regra, o único jeito de provar uma regra em texto. Os dois mutantes de `tests/mutantes/v048-regra-na-hora-da-decisao.json` (a frase sai; o PR espera a próxima rodada) morrem no `bin/forge-mutante`, guarda em `docs/regras/R-DECISAO.md:24`. Os testes que o diff toca (regra nova, orçamento de instrução, dono acima do projeto, governança, clareza, textos do dono, pergunta maior/menor) dão 78 OK. O fragmento `changelog.d/` está presente e o commit segue o Conventional Commits.

- ci: 71c1f9965e91ae110f7b2862024afe1c858e6b22 verde
