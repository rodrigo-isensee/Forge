---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-nome-com-controle
commit: 2c9a7e7c2c353f63cb6c72c32d6b02219182cf46
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, nomes escapados nas listas do `forge atualizar` (E900.410, PR 1806)

## Achados
- A1 (recomendado) bin/forge-atualizar:290 · Reproduzido em saída latin-1: nome fora do latin-1 nos trazidos dá UnicodeEncodeError depois do merge local; na develop, com a config padrão do git, saía em códigos. Sugestão: `sys.stdout.reconfigure(errors="backslashreplace")`, como em bin/forge-copia:2129.
- A2 (recomendado) bin/forge-atualizar:60 · `mostrar` repete o escape de `nome_seguro` (bin/forge-check:2889) e a função de mesmo nome de bin/forge-abrir-pr:159, com lista de categorias própria. Sugestão: uma função só num módulo `bin/forge_*.py`, importada pelos três.

## Sondas

## Parecer
Aprovado, com duas recomendações. Afrouxamento real: não.

- ci: 2c9a7e7c2c353f63cb6c72c32d6b02219182cf46 verde

Lido pelos check-runs do próprio commit: as 10 partes da suíte, a instalação, a catraca e a mutação da spec do diff concluídas e verdes.

## Respostas ao brief
- **O escape reaproveita o que já existe ou cria uma segunda versão?** Cria mais uma versão. As categorias são as mesmas de `nome_seguro`, do `forge-check`, e a forma `\uXXXX` é a mesma do `mostrar` do `forge-abrir-pr`. As diferenças são pequenas: `nome_seguro` põe aspas e `forge-abrir-pr` também escapa a crase e o byte fora do UTF-8. As duas moram em scripts sem extensão, que o `forge-atualizar` não importa, e não há módulo comum com essa função. São duas linhas, corretas e testadas, por isso não bloqueia (A2).
- **A leitura em bytes dos trazidos mantém a decisão de recusar ou seguir?** Sim. `trazidos` só imprime: não devolve valor, e quem a chama segue igual nos dois pontos de uso. O git com erro continua sem lista e sem parada, como na develop. O comando mantém as mesmas opções de `forge_versoes.git` (monitor de arquivos desligado e sem descer a submódulo). A recusa por árvore suja usa a lista de `mudancas_nao_salvas`, que devolve o mesmo valor: o escape entra só no texto.
- **Afrouxamento real: não.** Nenhuma regra, trava ou teste existente mudou. O aviso de configuração e hooks alcança mais arquivos: o de nome com acento, que na develop ficava de fora com a config padrão do git.

## O que foi conferido
- Sonda em repositório descartável, com a develop e o PR lado a lado: sem trazidos, com commit que não existe, árvore limpa, árvore suja e trazidos com acento. A decisão foi a mesma em todos os casos em UTF-8; mudou só o texto das listas. O espaço na ponta do nome, que a develop cortava, agora aparece.
- `tests/test_atualizar_nome_na_recusa.py` e `tests/test_atualizar_git_neutro.py`: 42 testes verdes aqui.
- A spec de mutantes cobre os quatro pontos de impressão, o acento, a leitura com `-z`, o byte fora do UTF-8 e a entrada vazia do fim.
- Tamanho: 13 linhas novas de código e um comportamento só. Fragmento do changelog presente.

## Por que A1 não bloqueia
Depende de um terminal fora do UTF-8 e de um nome que ele não representa. Nesse terminal, a develop já falha do mesmo jeito na lista de trazidos quando `core.quotepath` está em `false`. Em UTF-8, nada muda.

## Limites
O comando `forge atualizar` inteiro não foi rodado aqui: a sonda chamou as funções direto, e a saída latin-1 foi simulada na codificação da saída, não num terminal real.
