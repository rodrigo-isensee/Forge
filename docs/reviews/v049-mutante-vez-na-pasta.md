---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-vez-na-pasta
commit: 44e031b5f21db53f901ffdafbd811cca7e652b9b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049-mutante-vez-na-pasta (E1.1458, PR 1392, PR-2a do semáforo nos projetos)

Diff `ecbe080f..44e031b5` (a base é o head atual da `develop`): docstring de `esperar_a_vez` (`bin/forge-mutante:1749-1750`, só texto), três guardas em `tests/test_mutante_vez_na_pasta.py`, spec `tests/mutantes/v049-mutante-vez-na-pasta.json` (VP-M1 a VP-M4), mapa em `bin/forge-testes:230` e `:253`, expectativas do mapa em `tests/test_testes_tocados.py:643` e `:729-739` (volta E1.1471), fragmento `changelog.d/v049-mutante-vez-na-pasta.md`. Código: 3 linhas, dentro do teto H1.

## CI
- ci: 44e031b5f21db53f901ffdafbd811cca7e652b9b verde

Run CI 48635172362, `headSha` igual ao Revisar-sha: suíte 1/10 a 10/10, instalação, bateria e teto de pulados verdes; Catraca 48635172386 e Obsoletas verdes. O head do PR antes deste parecer, 19b7e325, só soma `docs/security/`.

## Ponto obrigatório: o código já lia hook e medida do plugin
- `git diff -U0 origin/develop 44e031b5 -- bin/forge-mutante`: só as duas linhas da docstring. Na `develop` (ecbe080f), `esperar_a_vez` monta o hook por `Path(raiz)`, roda com `cwd=raiz` e chama `teto_sem_vez(raiz, ...)` nos dois ramos; `teto_sem_vez` põe `Path(raiz) / "hooks"` no `sys.path`; o chamador passa `Path(__file__).resolve().parent.parent` (`bin/forge-mutante:1915`), a raiz do plugin.
- As três guardas rodam o `forge-mutante` copiado para `plugin/bin` com cwd no projeto, que traz `hooks/` próprio com marcas de importação: verdes no head, que é a `develop` mais a docstring (rodei só o módulo: `Ran 3 tests ... OK`). Provam o que o autor diz.

## Mutação (logs do Controlador, rodada fora do sandbox no rev 81784196)
- `mutante-1392-a.log`: VP-M1 (`:1751`), VP-M2 (`:1759`), VP-M3 (`:1758`), VP-M4 (`:1797`) `morreu`, sem `(erro)`: pelo contrato do `forge-mutante` (linhas 111-112), morte sem a marca é falha de asserção.
- `mutante-1392-b.log` (spec do teto sem vez): M1 a M7 `morreu`, nenhum `(erro)`, `rc=0` no log de prova.
- Entre 81784196 e 44e031b5 só saíram os 3 testes do PR-2b e mudou o mapa de `test_testes_tocados`; `bin/`, spec e as três guardas são os mesmos, e a prova vale no head.
- Leitura das mortes: VP-M1 faz rodar o `INTRUSO` do projeto (cwd do hook segue no plugin), e `assertFalse(plugin/intruso)` falha; VP-M2 a VP-M4 importam `hooks/agentes.py` do projeto, que grava `marca-agentes`, e o `assertFalse` das marcas falha antes do rc.

## Escopo
- Os 3 testes do PR-2b saíram na volta E1.1463 e voltam com o código; o docstring do módulo diz isso. Sem guarda nova nem mudada no diff (só docstring), e os mutantes declarados cobrem as linhas que o PR-2b vai tocar.

## Achados
- A1 (recomendado) tests/test_mutante_vez_na_pasta.py:60 · a pasta `sub/` e o `sub/x.txt` (linha 69) da fixture serviam só ao teste de subpasta, que saiu para o PR-2b; sobram sem uso aqui. Tirar ou deixar com o PR-2b dizendo que volta.
- A2 (recomendado) tests/test_mutante_vez_na_pasta.py:121 · três linhas em branco antes do `if __name__` (sobra do corte E1.1463); deixar duas.

## Parecer
Aprovado. O PR faz o que o PR-2a pede: guardas de comportamento, que rodam o script real, de que o hook e a medida sem a vez vêm do plugin, com quatro mutantes declarados que morrem por asserção, e o mapa do `forge-testes` com as expectativas alinhadas. A1 e A2 são de forma e viram cartão.
