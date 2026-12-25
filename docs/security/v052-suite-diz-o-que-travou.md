---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-suite-diz-o-que-travou
commit: e3bd0123b2f99287a8f02c464d595d4417243848
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052 E900.233 (PR 1763)

- ci: e3bd0123b2f99287a8f02c464d595d4417243848 verde

## Gatilhos
Gatilhos: CI/CD (mecanismo que roda a suíte nas partes do CI; nenhum workflow muda)

## Achados

## Sondas

## Detalhe dos achados
Aprovado, sem achado. Revalidação por delta: lido `4e0a93343..e3bd0123b`, com releitura do caminho do prazo inteiro em `scripts/suite-partes.py`. O parecer anterior (sobre `04c7de42f`) não tinha achado aberto.

- **A colheita só alcança filho deste processo e não esconde falha.** `colher_orfaos` (`scripts/suite-partes.py:77`) olha o morto sem recolhê-lo e só recolhe o que não está em `filhos`; ao achar um filho lançado, para e deixa o código para o `Popen`. A lista é a mesma que o lançamento preenche, já completa quando a espera começa. Sonda: três filhos que saem com 3, 0 e 7, cada um deixando órfãos mortos, conservaram os três códigos; nenhum morto sobrou e um processo vivo ao lado não foi tocado. O recolhimento não envia sinal.
- **O nome do teste só sai no alfabeto seguro.** O texto lido do registro passa por `UNIDADE_SEGURA` inteira (`scripts/suite-partes.py:146`), com até 200 caracteres, e a linha ainda tem escape e limite de tamanho. Sonda com sete registros (nome comum, quebra de linha, letra acentuada, caractere de direção, `%`, nome longo, bytes inválidos): sempre uma linha só, e o nome fora do alfabeto fica de fora. Um registro escrito pelo próprio teste pode, no máximo, indicar outro nome válido; isso não muda o veredito.
- **Ler o registro inteiro não abre caminho para verde.** Os processos já foram encerrados quando a leitura começa, e a develop também lê o registro inteiro na parte que termina (`scripts/suite-paralela.py:662`). Com 20 MB de registro comum, a leitura levou 0,31 s. O custo depende do texto, e não há teto de tamanho; se a leitura falhar ou demorar demais, a parte sai com erro ou cai no corte do job, nunca verde.
- **Prazo por fluxo:** o Diário tem 17 min num job de 20, os demais seguem com 12; o fluxo desconhecido cai no prazo menor. Um teste confere, em cada workflow que chama a parte, que o prazo cabe no job com 3 min de sobra.
- **Exposição:** saem os últimos 4000 caracteres do registro, como antes, mais o nome do teste. Nada além do que a develop já imprime.
- **Afrouxamento real: não.** A develop não tem prazo na parte; o de 17 min do Diário é maior que o da rodada anterior deste PR, mas segue sendo um limite a mais, que só reprova. Completude, conferência da árvore, teto de pulados e veredito não mudam.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do delta, `tests.test_suite_partes.PrazoDaParte` (8 testes, OK) e as sondas locais acima; a suíte inteira e a mutação do diff passaram no CI. O estouro não foi visto num job real do Actions. `gitleaks`, `actionlint` e `zizmor` ausentes nesta estação: o diff não passou por eles aqui.
