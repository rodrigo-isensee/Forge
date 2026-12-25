---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mapa-cobre-no-teste
commit: 0e7c9eb2998ed1818951fa5c88eb5dbf694df31f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, o módulo de teste declara em `COBRE` o que cobre (E900.99, PR 1746)

## Gatilhos
Gatilhos: controles do Forge (`bin/forge-testes`, que escolhe os testes do envio local).

## Achados

- A1 (recomendado) bin/forge-testes:1796 · o `COBRE` malformado entra em todo plano e conta no limite local de 1.000 testes; se o total passa do limite, o corte tira módulos que a base rodava, e o próprio malformado (reproduzido). Decidir o corte sem contar quem só entrou por `COBRE` malformado.
- A2 (recomendado) bin/forge-testes:578 · não explorável: no plano do diff, o caminho sem regra que um módulo declara sai da suíte completa e deixa de fora quem só o cita (reproduzido). Somar quem cita o caminho, como a linha 592 já faz, e corrigir o comentário da linha 541 ("só soma").

## Sondas

## Parecer
Aprovado, sem bloqueante.

afrouxamento real: não. O CI do PR segue rodando a suíte inteira e nenhuma regra, teste ou guarda sai. Hoje nenhum módulo declara nada, e o plano de cada caminho é o mesmo de antes. Há dois casos em que uma declaração futura encolhe um plano local, o A1 e o A2; o CI acusa os dois.

**Algum teste que hoje roda no plano local deixa de rodar?** Hoje, não. Nos 125 arquivos de `bin/`, `hooks/`, `scripts/`, `.github/` e `.githooks/`, o plano do diff é igual ao da base e o `--afetados` não perde módulo. Com declarações sorteadas em repositório de brinquedo (4.800 casos):
- **`--afetados`, o do envio:** nenhum módulo sai da lista planejada. A exceção vem depois dela, no corte por limite (A1).
- **Plano do diff do autor:** pode encolher. O caminho declarado em uma das três pastas, sem regra nem convenção, troca a suíte completa pelo plano dirigido (A2). É o que o desenho previu, e as exceções da convenção seguem na completa.

**O módulo é importado ou executado na leitura?** Não. Módulos que gravariam um arquivo se rodassem não gravaram nada, nem pelas funções nem pela linha de comando com `--listar`.

**`COBRE` torto, link ou ilegível falha para o lado de rodar mais?**
- **Torto, código que não compila, aninhamento de 5 mil níveis e arquivo de 20 MB:** o módulo entra no plano e não vale como regra, em até 0,3 s. A ressalva é o A1.
- **Link e ilegível:** não somam nem tiram; o plano é igual ao da base. O link solto para o script com o nome do arquivo e sem plano.

**Nome de caminho vira opção ou comando?** Não. O texto declarado só é comparado. Espaço, traço no começo, quebra de linha, `-k` e `--completa` como nomes de arquivo deram plano normal.

**Por que A1 e A2 não bloqueiam:** nenhum dá verde falso no merge. O malformado é reprovado por `CobreDeclarado`, e o corte avisa quais módulos tirou. No A2, simulei a declaração em dois scripts reais, e a conferência `MapaCobreOQueOsTestesLeem` reprovou, com 3 e 2 falhas, os leitores que ficaram de fora.

**Testes rodados aqui:** `tests.test_mapa_calculado` e `tests.test_testes_tocados.CobreDeclarado`: 17 testes, OK. Suíte e mutação (4 specs) lidas do CI.

- ci: 0e7c9eb2998ed1818951fa5c88eb5dbf694df31f verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código e sondas locais em pasta de brinquedo; nenhuma varredura externa. O ilegível foi simulado por erro de leitura, porque a sessão roda como administrador e lê qualquer arquivo.
