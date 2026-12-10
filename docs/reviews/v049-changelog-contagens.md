---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-changelog-contagens
commit: d5d67dd97b11bca48fc8c2eda9dbc45aa5d6e5ab
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (changelog-contagens, E1.1150)

- ci: d5d67dd97b11bca48fc8c2eda9dbc45aa5d6e5ab verde

## Achados
- A1 (recomendado) bin/forge-changelog:245 · a contagem das antigas de [Não publicado] soma toda linha que começa com "- ", também dentro de bloco cercado (```): sonda com "- antiga" e um bloco com "- dentro do bloco" imprimiu 3 entradas para 2 reais; nos fragmentos o bloco só entra indentado e não conta. Cartão nas ideias.

## Parecer
Aprovado no head d5d67dd9 (PR 1358, I-257).

- **Escopo:** 2 linhas de código em `release` (bin/forge-changelog:245-246), dentro do teto H1; um comportamento só (a frase da saída ganha `; M entrada(s) na seção`). O CHANGELOG gravado não muda (o `corpo` e a escrita vêm antes e ficam iguais) e `release --anexar` (linha 295) segue com a frase de hoje; os dois testes que conferem isso passam.
- **Contagem:** `ler_fragmento` já agrupa a continuação na entrada anterior (`atual[-1] += "\n" + linha`), então `len` das listas conta entradas, não linhas; nas antigas, só `- ` no início conta, e continuação indentada fica fora. Entrada vazia (`- ` sem texto) num fragmento é recusada pelo `ler_fragmento` antes da contagem (sonda: "formato inválido", rc≠0), então não há contagem de vazia. O único desvio achado é o A1 (bloco cercado nas antigas, caso raro, porque o `[Não publicado]` hoje só recebe fragmentos pela release).
- **Leitores da frase antiga:** grep em bin, scripts, tests, skills, hooks, .github e templates: nenhum código lê a saída de `release`; as citações em docs/qa e docs/reviews são registros históricos e o prefixo `[X.Y.Z]: N fragmento(s) juntado(s) e apagado(s)` continua idêntico (o acréscimo vem depois do `;`).
- **Testes:** os 5 de `tests/test_changelog_contagens.py`, um por vez com `FORGE_SUITE_PROCS=1`: OK cada um. Reaproveita `Base` e `forge_changelog` de `tests/test_changelog.py` sem editá-lo.
- **Mutantes:** rodei eu mesmo `bin/forge-mutante --processos 1 tests/mutantes/v049-changelog-contagens.json` (a primeira tentativa foi recusada pela carga; repeti com a máquina em folga): os dois mutantes da linha bin/forge-changelog:245 (troca por `len(arquivos)` e retirada das antigas) morreram, rc=0. O diff não muda guarda (`if`, `exit`, `return` de erro).
- **Afrouxa regra?** Não: só a mensagem de saída; nenhum invariante, teste ou trava sai.
- **Fragmento:** `changelog.d/v049-changelog-contagens.md` com o nome da branch e tipo Adicionado.
- **CI:** `gh pr checks 1358` no head d5d67dd9: todos os checks concluídos verdes, fora `bateria (espera parecer)`, que espera este parecer.
