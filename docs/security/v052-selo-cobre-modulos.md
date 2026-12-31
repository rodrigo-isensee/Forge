---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-selo-cobre-modulos
commit: 7ac61f4e4b8ff5fbefdc1fe04bb5e742fc457e73
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, o selo do resultado cobre os módulos (E900.1435, PR 2043)

**Rodada anterior** (head `abeb9273992236b72837c28d193d5557583c4763`): reprovado por um achado, o A1. O texto dela fica no git.

**Revalidação** (head `7ac61f4e4b8ff5fbefdc1fe04bb5e742fc457e73`): aprovado. O A1 está fechado, e o conserto não trouxe defeito de segurança. Lido só o delta entre os dois heads.

afrouxamento real: não. Comparado com a develop, o selo segue contendo o arquivo principal inteiro e soma os módulos: para dois selos baterem, é preciso tudo o que era preciso antes e mais. A pasta de compilados, que o delta tira do selo, também não entrava nele na develop.

Gatilhos: controles do Forge (`bin/forge-check`, protegido da catraca), autorização (o `Gravado-por` da concessão).

- ci: 7ac61f4e4b8ff5fbefdc1fe04bb5e742fc457e73 verde

## Achados

## Sondas

## Detalhe dos achados
**A1 fechado.** `tests/test_pr_hook_rapido.py:190` só renomeia um módulo, com o mesmo conteúdo e na mesma posição da ordem, e exige selo diferente. Reproduzido: com o nome tirado do selo (`bin/forge-check:2322`) numa cópia descartável, esse teste reprova, e só ele; no head, os 9 testes da classe passam. O check de mutação do head está verde.

## O que o delta muda
1. **Pasta que não se lista** (`bin/forge-check:2306`): antes o erro era ignorado; agora o selo é sorteado e não vale para ninguém. Só aperta. O único erro ignorado é o do módulo que é um arquivo, e o conteúdo dele entra no selo do mesmo jeito. Nas sondas, link quebrado e link em ciclo também dão selo sorteado.
2. **Compilado de módulo em forma de pasta** (`bin/forge-check:2308`), a pergunta do autor: ficar fora do selo é aceitável. Sem isso, o próprio import mudaria o selo, e o `forge-check` recusaria o resultado que ele mesmo gravou. A exclusão é estreita: vale só para a pasta com esse nome exato, dentro de um módulo em pasta. Compilado em outro lugar, nome parecido, outra caixa e arquivo comum com esse nome mudam o selo. Hoje não há módulo em pasta, e o limite é o mesmo que os módulos em arquivo já tinham. O corpo do PR o declara.
3. **ADR 0018 e fragmento:** só descrevem o que o código faz.

## Respostas do brief
1. **Versão com módulo alterado não vale em outra:** conferido de novo no head, cada caso numa cópia nova. Fonte alterada, módulo renomeado, link, nome parecido, pasta com o mesmo nome e compilado ao lado do módulo mudam o selo; a ordem de leitura não o muda. O limite do compilado está no item 2 acima.
2. **`bin/forge_pareceres.py` e `bin/forge_decisao_ids.py` fora do selo: recomendação para outro corte, não furo explorável deste.** O delta não toca nisso. Já era assim na develop, e o resultado gravado não é o último portão: no Forge, o CI confere os pareceres antes do merge; no projeto, o merge refaz a conferência (`hooks/parecer.py:973`). O corpo do PR declara o limite.
3. **Nada que a develop recusa passa a ser aceito.** O leitor segue exigindo selo igual (`bin/forge-check:2386`), e a concessão com outro `Gravado-por` não é íntegra (`bin/forge_autorizacao.py:148`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do delta; 17 sondas do selo em cópias descartáveis; a classe `SeloCobreOsModulos` (9 testes, `OK`); a guarda do A1 tirada à mão; o CI do head (run 52981819443, concluído com sucesso). A pasta sem permissão de leitura foi conferida pela leitura do código e pelo teste com falha simulada (`tests/test_pr_hook_rapido.py:235`), porque aqui o usuário lê tudo.
