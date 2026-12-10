---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-vermelho-teste
commit: 72d3ed840988502fb070fc7f9b024cb21f26b609
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 E1.926 (1ª rodada do PR 1312, cartão G1, E1.923)

Diff lido: `git diff 436483d2...72d3ed84` (`bin/forge-testes`, `tests/test_forge_testes_vermelho_teste.py`, três specs de mutante, fragmento do changelog).

## Gatilhos
Gatilhos: arquivo de controle (`bin/forge-testes`, prova de vermelho e envio), entrada de linha de comando que vira nome importado pelo executor de teste.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que o brief pedia:

- **Nenhum nome de `--modulos` chega a shell nem a caminho fora de `tests/`** (`bin/forge-testes:152`, `:1493`, `:1121`, `:1154`, `:975`, `:982`). O sufixo novo é opcional e fechado (`\.test[A-Za-z0-9_]*` só depois de `.Classe`), validado por `fullmatch` antes de qualquer cópia; o processo filho recebe o nome em lista de argumentos (sem shell); o arquivo do módulo sai de `CLASSE_NO_FIM` (`:153`, `:1171`) e precisa estar em `todos` (arquivos reais de `tests/`); o nome do registro fica no diretório temporário, sem `/` nem `..` possíveis. Sondas locais, todas recusadas no uso com rc 2 e nada montado: `test_lib.T.test_um$(id)`, o nome com quebra de linha no fim, `test_lib.T.Test_um`, `test_lib.T.test_um.test_um`; o teste novo cobre `t;rm`, `/`, `..`, partes a mais e `.Outra`.
- **Nunca sai verde sem rodar** (`bin/forge-testes:1166`, `:1197`). O id pedido que não aparece no registro do HEAD vira sem veredito (rc 2) com o nome pedido. Sondas de falha fechada, todas rc 2: método `test_*` de mixin que não é caso de teste, `classmethod` com nome de teste (o carregador não monta caso: sem registro nas duas cópias) e apelido de classe (`Coisa = T`: o id registrado é o da classe real, a checagem não acha o pedido). O caso válido dá rc 0 com uma linha só (`H=ok · B=falha · prova`).
- **Ataques do lote G1 cobertos** por `tests/test_forge_testes_vermelho_teste.py`: 1 e 6 (veredito do teste e prazo), 2 (inexistente sem veredito), 3 (`M.Classe` e módulo inteiro iguais), 4 (dois testes da mesma classe), 5 (recusa de uso antes de montar cópia e sem gravar o registro de execução). 5 OK localmente; `tests.test_testes_tocados.Vermelho` (molde do PR 1061, `M.Classe`) 40 OK.
- **Sem afrouxamento.** Nenhuma linha da catraca, do `planejar` nem do caminho sem `--modulos` mudou; o `--vermelho` segue evidência marcada `(restrito por --modulos)`, e a suíte inteira fica no CI. A spec nova `tests/mutantes/v049-testes-vermelho-teste.json` morre inteira no `72d3ed84` (`forge-mutante`: as cinco trocas em `bin/forge-testes:152`, `:153` e `:1166` morreram); as duas specs antigas reancoradas (`tests/mutantes/v048-vermelho-por-classe.json:9`, `tests/mutantes/vermelho-tests-evals.json:9`) mantêm a mesma troca, e `forge-mutante --conferir --base origin/develop` diz que o trecho de cada spec está no lugar.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sondas locais num repositório de brinquedo (biblioteca padrão), `forge-mutante` na spec nova e `--conferir`, os testes do delta um por vez, check-runs do head. Faltaram no PATH o varredor de segredos e o SAST da lista da skill (lacuna; o diff não traz segredo nem dependência).
