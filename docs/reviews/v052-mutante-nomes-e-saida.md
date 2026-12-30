---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-nomes-e-saida
commit: 00c93ef0c8a2cdeeeed2d1c024b037b21299c66b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: nomes e saída da ferramenta de mutação (PR 2002, E900.1082)

## Parecer
Aprovado, sem achados. Os três casos do PR estão fechados em `bin/forge-mutante`, e o diff não traz mudança fora deles.

- **Limpeza do nome:** a `--conferir` e a `--cobertura` usam a `sem_controle`, que o arquivo já tinha, nas quatro saídas que levam nome de arquivo (a lista e a recusa de cada modo). A limpeza é na impressão; o código de saída segue calculado pelas mesmas linhas.
- **Nome fora do UTF-8 na árvore:** a `specs_na_arvore` passa a guardar o nome como está no disco, e o `ler` o recusa com código 2, como já era no commit. Os outros consumidores da lista (`specs_do_arquivo`, `specs_do_trecho`, `ids_repetidos`) tratam a recusa como a de qualquer spec ilegível.
- **Spec que não se lê como JSON:** a `ler_spec` é a leitura única dos dois modos e cobre também o inteiro acima do limite, com o nome da spec.
- **Mutantes realinhados** (`tests/mutantes/guarda-sem-mutante-6.json` e `guarda-sem-mutante-7.json`): guarda e teste são os mesmos; só o trecho acompanha a linha de hoje. O do teto da spec continua tirando o teto, agora na `ler_spec`; o do byte fora do UTF-8 continua tornando estrita a leitura padrão do `git`. Os dois passaram na mutação do CI.
- **Tamanho:** 26 linhas a mais e 16 a menos de código, dentro do limite por item.

afrouxamento real: não. Nenhuma recusa, asserção ou guarda saiu; a spec de nome fora do UTF-8 na árvore, que saía com código 0, passa a sair com 2, e os dois mutantes realinhados provam o mesmo que antes.

## Provas
- `python3 -m unittest -q tests.test_mutante_nomes_e_saida`: 8 testes, OK.
- `forge-mutante --conferir` e `--cobertura` com `--base` na develop de partida: rc 0 nos dois, sem condição sem mutante.
- Dez sondas próprias em repositórios descartáveis, com a ferramenta da develop de partida e a do PR: separador de linha Unicode, retorno de carro e ESC no nome, id repetido entre specs, spec não versionada de nome fora do UTF-8 com outro arquivo no diff, inteiro enorme na `--todas`, nome estranho em Python e em shell na `--cobertura` e trecho que não aplica. Nas que reproduzem os três casos, a develop erra e o PR acerta; nas demais, o código de saída é o mesmo.
- Suíte e mutação do diff: as do CI, sem refazer.

- ci: 00c93ef0c8a2cdeeeed2d1c024b037b21299c66b verde
