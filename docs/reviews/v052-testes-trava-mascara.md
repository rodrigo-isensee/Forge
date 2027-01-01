---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-trava-mascara
commit: 7c6d4794860fd4dc400f9c5a3694f16d336e89b4
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052 (E900.1599), testes da trava, do locale e da máscara do fechamento (PR 2073)

Duas rodadas: o diff inteiro no head `002720d5574abcac478bef870946423c07fe64c3`, aprovado, e a revalidação do delta até o head do frontmatter, no fim do arquivo.

Lido na 1.ª rodada: o diff inteiro contra a base (`987e016236f918825bbb89da9148a15437bd3a91`), 2 commits e 6 arquivos, só testes, spec de mutantes e fragmento; no `bin/forge-fechar`, as guardas que os testes cobrem; o corte do plano em `bin/forge-testes`.

## Sondas
- S1 · 1.ª rodada: os testes declarados, sem mutante · espera: verdes · obtido: verdes
- S2 · 1.ª rodada: os 11 mutantes da spec nova, um por vez, com o teste declarado · espera: todos caem por asserção · obtido: 11 de 11 com FAIL, nenhum ERROR
- S3 · 1.ª rodada: os 2 mutantes antigos da trava (volta ao lugar; vira `mesclado`) · espera: caem por asserção · obtido: FAIL nos dois, no `assertTrue` novo
- S4 · 1.ª rodada: locale inexistente nos testes da trava e das faixas, com `CI=true` · espera: reprovam · obtido: FAIL nos dois, com o nome do locale
- S5 · 1.ª rodada: o mesmo, sem `CI` · espera: avisa e segue · obtido: OK com 2 avisos "a guarda do dígito fica sem prova nesta máquina"
- S6 · 1.ª rodada: junção simulada com a `develop` em d30ecbb7f213d1448442d1803523fe36f4d0e9de · espera: sem conflito, specs e plano válidos · obtido: isso
- S7 · delta: os testes do locale, do contador e da máscara, sem mutante · espera: verdes · obtido: 5 testes OK; os 4 do locale e do contador também OK com `CI=true`
- S8 · delta: os 4 mutantes novos da máscara, um por vez · espera: caem por asserção · obtido: FAIL nos 4, com a sobra do valor visível no log da falha
- S9 · delta: o mutante que tira o LOCPATH da conferência e o que troca `=~` por `==` · espera: caem por asserção · obtido: FAIL nos dois
- S10 · delta: teste do contador com o locale escondido por um LOCPATH vazio, com `CI=true` · espera: reprova e diz o que fazer · obtido: FAIL, com o `localedef` e o LOCPATH na mensagem
- S11 · delta: o mesmo, sem `CI` · espera: avisa e segue · obtido: OK com o aviso
- S12 · delta: junção simulada com a `develop` em 144034f4fa9b8b26aace75f09dd2fc049cedae1e · espera: sem conflito, specs e plano válidos · obtido: isso, 50 testes OK

## Parecer
**Aprovado**, sem achado aberto. A recomendação A1 da 1.ª rodada foi atendida no delta.

afrouxamento real: não. Nenhuma linha de `bin/`, de hook ou de `tests/config.json` muda, e o limite do plano é o mesmo.

- ci: 7c6d4794860fd4dc400f9c5a3694f16d336e89b4 verde

### Asserções
- Comparei, teste a teste, os três módulos tocados na base e no head: nenhum teste sumiu e nenhuma asserção saiu. Entraram cinco testes e dois `assertTrue`.
- Os dois mutantes antigos da trava seguem com a mesma guarda, a mesma troca e o mesmo teste; a spec deles não está no diff. Muda só a forma da queda: antes, erro de leitura do arquivo; agora, asserção com mensagem.

### Locale
- A conferência usa o mesmo operador da guarda do script (`=~`), e o teste que a compara com o `locale -a` cai se ela voltar ao `==`. (No delta, a comparação passou a ser com o bash; ver a revalidação.)
- No CI o locale ausente reprova; fora dele, o aviso diz que a guarda ficou sem prova.
- A suíte local em duas partes do `scripts/suite-partes.py` liga `CI=1` de propósito, para imitar o servidor; nela o locale ausente também reprova. É o lado seguro.

### Mudança de módulo
- Os dois testes que foram das faixas para a trava nasceram neste PR; nenhum teste da base mudou de lugar.
- No plano de `bin/forge-fechar`, medido na base de hoje, no head e na junção, entram a trava, as faixas e o `test_fechar_ensaio_igual`. Ficam fora os mesmos dois módulos de antes (`test_forge` e `test_hooks`).

### Junção com a `develop`
Sem conflito e sem arquivo em comum: o PR 2071 mudou `bin/forge-fechar`, que este PR não toca. Na junção simulada passaram a conferência de todas as specs com a fonte, o teste do plano, as faixas e os testes do locale. Não é preciso trazê-la antes da junção.

### Testes e CI
- CI do head da 1.ª rodada: todos os checks concluídos e verdes, com as 10 partes da suíte, a instalação, a catraca e a mutação da spec do diff.
- Aqui rodei só os testes declarados e as sondas, em cópias descartáveis. Não rodei a suíte inteira nem o `bin/forge-mutante`.

## Revalidação do delta
Delta lido: `002720d5574abcac478bef870946423c07fe64c3..7c6d4794860fd4dc400f9c5a3694f16d336e89b4`, um commit e 6 arquivos: quatro de teste, a spec de mutantes e o fragmento. O resto do parecer vale da 1.ª rodada.

### O achado A1 está fechado?
Sim. Era uma recomendação: o teste do contador herdado do git usava `en_US.UTF-8` sem conferir se ele existe. Agora ele chama `exigir_locale` na primeira linha (`tests/test_fechar_git_neutro.py:196`), e com o locale escondido reprova no CI e avisa fora dele.

### O conserto trouxe defeito novo?
Não achei.

- **Máscara:** o teste exige os seis prefixos mascarados em sequência exata, até o fim da linha. Qualquer sobra do valor quebra a sequência, então ele é mais forte que o laço por prefixo que saiu. Os quatro mutantes de cobertura parcial caem.
- **LOCPATH:** a conferência passa a levá-lo, como o script sob teste. Sem ele no ambiente, vai vazio, e o locale instalado continua achado.
- **Comparação do locale:** o teste compara o veredito com o `=~` do bash, não mais com o `locale -a`. Numa máquina em que o locale existe e não casa o dígito, este teste deixa de reprovar; quem reprova no CI são os testes que chamam `exigir_locale`. Nenhuma prova se perde.
- **Mensagem:** numa linha só, com o comando de instalação e o que conferir.

### Afrouxamento no delta
Não. Nenhum controle fica mais fraco: só mudam testes, e os que mudaram exigem o mesmo ou mais.

### Junção com a `develop` de hoje
A `develop` mudou `bin/forge-fechar` e `bin/forge-testes` depois da 1.ª rodada. Na junção simulada não há conflito, e passam a conferência de todas as specs com a fonte, os testes do corte do plano e os testes do delta. O plano de `bin/forge-fechar` tem os mesmos 51 módulos da `develop`. Não é preciso trazê-la antes da junção.

### Testes e CI do delta
- CI do head: suíte nas 10 partes, instalação, catraca e mutação da spec do diff concluídas e verdes. Só `bateria (espera parecer)` está pendente, à espera dos pareceres.
- Aqui rodei só os testes do delta, seis mutantes e as sondas, em cópia descartável. Não rodei a suíte inteira nem o `bin/forge-mutante`.
