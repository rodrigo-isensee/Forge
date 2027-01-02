---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-conformidade-verde-rapidos
commit: 07b1af9773d3b56a5a0288939f6a1c8252947d36
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052 E900.1798 (PR #2099)

Gatilhos: teste de controle do Forge (`tests/test_conformidade_verde.py`, que cobra as recusas do hook `conformidade`).

Lido: o diff inteiro de `c5ed6a38` a `07b1af97`, os três pontos que usam o lançador (`tests/test_conformidade_verde.py:324`, `:616` e `:649`), a entrada do hook (`hooks/conformidade.py:6079`) e o tratamento do compilado em `bin/forge-mutante:249-260` e `:642-651`. Nenhuma suíte nem mutação rodou aqui; a prova da mutação é do QA.

CI do head: verde (run 53244989028, com as dez partes da suíte, as verificações longas e a instalação). Pendentes só os dois status que esperam os pareceres.

afrouxamento real: não. Comparada a árvore sintática do arquivo de teste nos dois commits, só a constante do lançador mudou: nenhum teste, comando, papel ou asserção saiu ou mudou, nem os de recusa nem os de registro vazio. As recusas seguem cobrando o código 2 e o ID da regra.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido, numa cópia descartável de `hooks/` e `bin/`, com o lançador antigo, o novo e o script direto:

**Mesmo resultado.** Seis comandos (três recusados, três livres) e três entradas sem dados válidos (vazia, JSON cortado e lista) deram código, saída e mensagem idênticos nos três modos. As recusas trouxeram o ID da regra.

**Outro módulo no lugar do hook.** O filho roda isolado (`-I`) e a pasta `hooks/` entra em primeiro no caminho de busca: um arquivo de mesmo nome na pasta corrente não foi carregado. Uma pasta `hooks/conformidade/` ou um compilado versionado poderia valer no lugar do fonte, mas nenhum existe no head e a catraca pede o rótulo do dono para os dois (`PROTEGIDOS`, `tests/catraca.py:54`, e `FORMA_COMPILADA`, `:1551`). Sem o fonte, o filho saiu com 1, e os testes cobram 0 ou 2.

**Compilado velho.** Com o fonte mudado, o filho recompilou e seguiu o fonte novo, e o mesmo na volta. Limite conhecido do interpretador: fonte trocado com o mesmo tamanho e a mesma data segue no compilado anterior, o que a sonda confirmou. Não é achado: exige manter a data do arquivo na máquina local, e quem decide o merge é o CI, que parte de um checkout limpo e sem cache de compilado nos workflows. Na mutação, `gravar` (`bin/forge-mutante:647`) dá a cada escrita uma data única, o que fecha esse caso.

**Onde o compilado é gravado.** Em `hooks/__pycache__/` da própria árvore testada, fora da pasta descartável do teste. Isso já acontecia: outros testes importam o mesmo módulo (`tests/test_hooks.py:268`, `tests/test_conformidade_verde.py:274`). O git o ignora. O hook de verdade roda como script, que o interpretador sempre lê do fonte; quem o importa como módulo recebe um compilado gerado do mesmo fonte.

**Chamada como em produção.** O script direto segue coberto em `ComProjeto` (`tests/test_conformidade_verde.py:43`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e sondas locais em cópia descartável. O diff não traz credencial, dependência nem configuração.
