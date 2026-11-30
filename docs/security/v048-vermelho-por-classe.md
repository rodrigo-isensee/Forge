---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vermelho-por-classe
commit: df7800f0b4d4bf69638cf61e9fbe76d0dfa3f0fd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 E14.776 (1ª rodada do PR 1061, E14.750)

Diff lido: `git diff c7616aea...df7800f0` (`bin/forge-testes`, `tests/test_testes_tocados.py`, três specs de mutante, fragmento do changelog).

## Gatilhos
Gatilhos: arquivo sensível da catraca (`bin/forge-testes`), entrada de linha de comando que vira nome importado pelo executor de teste.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que o ponto do brief pedia:

- **O nome com classe não abre caminho nem execução nova** (`bin/forge-testes:149`, `:150`, `:1018`, `:1362`). `NOME_DE_MODULO` só ganhou um sufixo opcional `\.[A-Z][A-Za-z0-9_]*`; o nome continua passando por `fullmatch` e, sem a classe, precisa estar em `todos` (arquivos reais de `tests/`) antes de chegar a `loadTestsFromName(f"tests.{modulo}")` (`:872`) e ao nome do registro em `$TMPDIR` (`:1051`), sem `/` possível. Sonda local da expressão: `test_lib.T` e `evals.test_x.Classe` aceitos; `test_lib.T.test_um`, `test_lib.t`, `test_x.T.U`, `../test_x.T`, `test_x.T;rm`, `test_x.T/../a`, `tests.test_x.T` cru e `test_x.T` com quebra de linha recusados.
- **O vermelho continua provado e falha fechado** (`bin/forge-testes:1063`, `:1064`, `:1067`, `:1071`). A base do módulo (`testes_da_base`) e o "módulo mudado" (`classificar`, linhas que passam na base) usam o arquivo, não o nome com a classe: restringir à classe não transforma falha da entrega em dívida pré-existente nem ganha prova herdada. Classe inexistente cai no HEAD (erro de carga) e dá rc 1; nome em maiúscula que não é classe de teste não deixa registro e dá sem veredito (rc 2). A saída marca `(restrito por --modulos)` com a classe na lista, como já fazia com o subconjunto de módulos; o `--vermelho` segue evidência, e a suíte inteira continua no CI.
- **A catraca não afrouxou.** Nenhuma linha de `CATRACA`, do `planejar` nem do caminho sem `--modulos` mudou; os mutantes antigos (`tests/mutantes/v0478-selecao-testes.json:59`, `tests/mutantes/vermelho-tests-evals.json:9`) só acompanharam a grafia nova, com a mesma troca no `para`. Os cinco novos (`tests/mutantes/v048-vermelho-por-classe.json`) morrem no `df7800f0` (`forge-mutante`: M1 a M5 morreu).
- Testes novos rodados localmente: os quatro `test_vermelho_por_classe_*` de `tests/test_testes_tocados.py:1379` a `:1416`, OK.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. CI do `df7800f0`: suíte 3.12 (5 partes), bateria 3.14, passos, verificações longas, instalação, catraca e conferência verdes; só `bateria (espera parecer)` pendente, à espera dos pareceres. Ferramentas: leitura do diff, sonda local da expressão (biblioteca padrão), `forge-mutante` na spec nova, os testes novos, check-runs do head. Faltaram no PATH o varredor de segredos e o SAST da lista da skill (lacuna; o diff não traz segredo nem dependência).
