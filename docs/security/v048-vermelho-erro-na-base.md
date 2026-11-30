---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vermelho-erro-na-base
commit: 30a42c678373c8327e1d3040db32acd703695847
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (VERMELHO-ERRO-NA-BASE, E14.701), 1ª rodada do PR 1050 (E14.721)

Gatilhos: controle do Forge (`forge-testes --vermelho` emite a prova de vermelho que os pareceres e o `R-PROVA` usam).

Lido: `git diff b8a052cd..30a42c67` (`bin/forge-testes`, `tests/test_testes_tocados.py`, `tests/mutantes/v048-vermelho-erro-na-base.json`, fragmento do changelog) e, fora do diff, o caminho inteiro que alimenta `classificar` (`Registro.anotar`, `executar`, `rodar_modulo`, `da_base`, `testes_da_base`, o laço de `vermelho`).

Ponto do brief (erro de carga e do módulo ou do setup seguem sem veredito, rc 2): conferido, nenhum vira prova. A guarda real é `b.get("id") == h.get("id")` em `bin/forge-testes:923`: a falha de carga do módulo, o `setUpClass` e o `setUpModule` chegam por `da_base` com a chave do módulo ou do setup, nunca com o id do teste; e o `import` em tempo de execução que cai por sintaxe ou por módulo ausente fica em `ERROS_DE_CARGA`. Sondas de ponta a ponta (repositório de brinquedo, a ferramenta no head), todas com o resultado esperado:
- carga do módulo de teste quebrada na base por sintaxe ou por `ValueError` no topo: rc 2, `sem veredito (… executor sem registro em B)`;
- `setUpClass` e `setUpModule` com `ValueError` na base: rc 2, `B=erro · sem veredito`;
- `import` dentro do teste de um módulo de produção que, na base, importa um módulo inexistente: rc 2, `sem veredito`;
- exceção real da produção na base (`int('x')`): rc 0, `prova (exceção)`.
Os testes novos (`ClassificacaoDoVermelho` inteiro e os dois de `Vermelho`) rodaram verdes nesta cópia (18 testes, OK). Os mutantes M1 a M3 cobrem a ordem `api` antes da exceção, a igualdade de id e o conjunto de carga.

## Achados
- A1 (recomendado) bin/forge-testes:923 · A exceção na base agora prova, e H roda antes de B com o mesmo TMPDIR: teste igual que deixa estado fora da cópia (O_EXCL num caminho fixo) dá prova (exceção), rc 0, sem tocar a produção; antes era sem veredito. Rodar B antes de H ou dar TMPDIR próprio a cada cópia.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `bin/forge-testes:923` (a exceção com o id do próprio teste vira `PROVA[2]`) somada à ordem fixa `("H", cabeca_dir), ("B", base_dir)` do laço em `bin/forge-testes:1048` e ao `ambiente_da_copia` (`bin/forge-testes:804`), que repassa o mesmo `TMPDIR` e o mesmo `HOME` às duas cópias. Caminho: o teste novo, idêntico nas duas cópias, cria no H um arquivo num caminho fixo fora da cópia (`os.open(p, O_CREAT|O_EXCL)` em `tempfile.gettempdir()`); no B o mesmo passo levanta `FileExistsError` com o id do teste, e a ferramenta imprime `H=ok · B=erro · prova (exceção)`, rc 0, embora a mudança de produção (`V = 1` para `V = 2`) não seja tocada pelo teste. Na base da branch (`b8a052cd`) o mesmo cenário dá `sem veredito`, rc 2. Quem: o autor (agente) com um teste dependente de estado, por descuido ou para fabricar o vermelho; ganho: prova de vermelho falsa num controle do Forge. Proporcionalidade: a mesma classe já existia por asserção (o teste que confere a existência do arquivo antes de criá-lo dá `prova (asserção)`, rc 0, na base `b8a052cd`), por isso é recomendação e não bloqueio; o PR alarga o caminho para o caso acidental mais comum (o erro de estado vira prova sem que ninguém escreva asserção). Severidade: baixa. Correção mínima: no laço de `vermelho`, rodar a cópia B antes da H (o estado deixado pela base derruba o HEAD, que vira `falha da entrega`, falha fechada) ou dar a cada cópia um `TMPDIR` próprio em `ambiente_da_copia`; a primeira fecha também a variante por asserção. Teste: o cenário acima, que deve sair `sem veredito` ou rc 1, nunca rc 0. Esforço: P. Dono: o autor do PR (dono de `bin/forge-testes`).

Observação sem achado: `ImportError` em `ERROS_DE_CARGA` (`bin/forge-testes:801`) não é alcançado por `classificar`, porque `ERROS_DE_API` o pega antes como API ausente; o comportamento é o mesmo da base, sem efeito de segurança.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não traz segredo, comando externo novo nem leitura de entrada nova (lido à mão). Varreduras de segredo, de workflow e de dependências não estão no PATH desta estação (lacuna registrada); o diff não toca workflow nem dependência. Suíte inteira: no CI do PR 1050, no head `30a42c67`.
